# DocoDive — Content Governance, Copyright & Educational Quality Policy

**Version:** 1.0 · 20 November 2026 (PKT)\
**Status:** Proposed internal operating policy — founder approval, repository verification and jurisdiction-specific legal review pending.\
**Owner:** DocoDive founder / ProgrammingPioneer.\
**Canonical destination:** `docs/CONTENT_POLICY.md`\
**Scope:** Public library, PDF reader, contributor uploads, Learning Hubs, practice, future integrated Synapse, community, profiles, reviews, Official Support, help content, Admin Studio, emails, search, marketing and future CodeLab/AI features. Applies even when advertisements are disabled.

## 1. Purpose and permanent commitments

DocoDive exists to make reliable educational material accessible to students worldwide, initially focusing on programming, statistics, data science and related disciplines. Students must not pay for educational access. Advertising is the sole approved revenue model; it must never justify publishing infringing, unsafe or low-quality content. No subscriptions, paid lessons, affiliate schemes, donations or premium access may be introduced by an agent. Keep one DocoDive account and product; Synapse is a planned internal assessment capability, not a second user identity system.

This policy defines internal requirements, not a declaration that all content is licensed, that the current site is compliant, or that any legal safe harbor or advertising approval has been obtained. Public-facing terms and guidance must accurately describe verified practices. Obtain qualified legal advice for contested copyright, legal orders, jurisdiction-specific duties and child safety reporting. Do not promise capabilities, response times or legal protections that the founder cannot sustain.

**Non-negotiable:** no unauthorized PDFs; no unauthorized redistribution of commercial textbooks; no paywalls; no unreviewed automatic publication; no fabricated educational data, ratings, metrics or endorsements; no unlawful harassment, exploitation, fraud or unsafe content; no exposing private user data; no weakening access control to simplify moderation.

## 2. Authority, sources and repository boundaries

Follow system safety, law and explicit founder directions, then `AGENTS.md`, `docs/MASTER_PROMPT.md`, `docs/PRD.md`, verified architecture, `docs/PHASES.md`, `docs/DESIGN_SYSTEM.md`, `docs/LAYOUT.md` and relevant specialized policies. These establish product intent; actual code/config/tests establish implementation facts. Report conflicts instead of silently overriding code or documents. No instruction permits unlawful publishing or evading provider rules.

Inspected for this document: `MASTER_PROMPT.md` (sections 8, 13, 14, 16, 18), `BUSINESS_MODEL.md` (sections 5–8, 13, 16), `PHASES.md` (Day 4 and phases 05, 11, 15–18), `AGENTS.md`, `PRD.md` and the earlier uploaded project tree. File names are evidence of candidate inspection locations, not proof of behavior or successful tests. The existing repository is a Flask/Jinja application using TiDB/MySQL, R2 storage and existing admin/support workflows per project documentation. Verify actual runtime and access policies. Do not add a parallel content management system without necessity.

| Candidate source area from uploaded tree | What Codex must verify |
|---|---|
| `app.py`, `pdf_delivery.py`, `document_intelligence.py`, `final_upload.py` | Upload, metadata extraction, storage, approval, file serving and download entrypoints; whether any bypass exists |
| `admin/admin_routes.py`, `admin/security.py`, `admin/studio.py`, `admin/support_team.py` | Server-side moderation permissions, approval/deletion, reasons, audit trail |
| `community_presentation.py`, `community_staff.py`, `support_operations.py`, `team_workspace.py` | Reporting, community actions, escalation and ticket confidentiality |
| `learning_content.py`, `learning_tracks.py`, `learning_catalog/` | Lesson provenance, question bank and practice content ownership |
| `public_presentation.py`, `seo.py`, `static/sw.js` | Hidden-content exposure via discovery, canonical pages, feeds, cached responses |
| `templates/user/`, `templates/admin/`, `templates/team/` | Actual submission, review, support, legal and rights display controls |
| `migrations/`, `db_indexes.sql` | Existing status/permission/audit fields and constraints; never rewrite applied migrations |
| `tests/test_upload_*`, `tests/test_pdf_*`, `tests/test_storage_boundaries.py`, `tests/test_security_regressions.py`, `tests/test_support_operations.py`, `tests/test_practice_*` | Existing fixtures, enforcement assertions and gaps; verify exact names before running |

The approved 43-reference UI is a composition guide only. Illustrative book covers, author names, ratings, charts, filenames, licenses and sample users are not permission or production content. Maintain the established design system and actual user permissions. No code edits, live uploads, production access, schema changes or content removals are authorized by this document alone.

## 3. Content taxonomy and ownership

| Content type | Required evidence / handling |
|---|---|
| Hosted PDFs, notes, slides | Exact edition/file rights, redistribution and ad-supported use permission, safety scan and approval |
| External resource links | Legitimate source, destination safety and relevance; no pirate mirror, proxy or access-control bypass |
| Original lessons, roadmaps, tutorials | Author, original writing or licensed sources, technical/subject review, revision history |
| Code snippets, notebooks and datasets | Separate code/data license, dependencies, sanitized data, tested examples where practical |
| Questions, solutions, quizzes | Provenance, license, answer accuracy, clear explanation, version and reviewer |
| Reviews, comments, discussions, profile bios | User authorship, policy compliance, privacy and moderation; no fabricated engagement |
| Cover images, illustrations, icons, fonts, audio | Independent asset rights and attribution; a book license may not cover artwork |
| Support tickets and attachments | Restricted operational records, not public content; redact before any approved reuse |
| Help articles, release announcements, SEO metadata | Verified product facts, editorial owner, accessible writing, no misleading claims |
| AI-assisted material | Human responsibility, source and accuracy checks, no sensitive inputs or auto-publication |

Contributors retain ownership of their original contributions unless a separate valid agreement says otherwise. Draft public terms should request only the rights DocoDive needs for approved hosting, display, distribution and moderation, with clear scope and termination provisions reviewed by counsel. Do not automatically relicense a third-party work or claim exclusive rights. Credits are not ownership proof. Contributor permission does not extend to copyrighted images, datasets, excerpts or other material they did not create.

## 4. Copyright and license decision matrix

Use the exact license/version and authoritative source. Verify the licensor actually controls the rights. A free download, a GitHub link, library purchase, open-access label, absence of a copyright notice or educational purpose is not sufficient permission to host copies. Code licensing is separate from book/content licensing. Public domain status may vary by jurisdiction and edition; translations, annotations and illustrations can have distinct rights.

| Rights status | Default DocoDive decision |
|---|---|
| Original work by verified rights holder | Permit only after documented distribution/commercial scope and review |
| CC0 / public domain | Potentially allow after verifying designation, relevant jurisdictions and third-party elements; credit provenance |
| CC BY | Potentially allow commercial reuse if all applicable license requirements and attribution met |
| CC BY-SA | Potentially allow; preserve notices and apply compatible ShareAlike license where adaptations are shared; review collection vs adaptation |
| CC BY-ND | Potentially allow sharing unchanged work; do not distribute adaptations/translation without separate permission; verify transformation specifics |
| CC BY-NC, BY-NC-SA, BY-NC-ND | Hold by default in an advertising-supported product; require specific commercial permission or approved legal analysis of proposed use; disabling ads on one page alone is not proof of eligibility |
| Publisher-specific open license | Review exact terms, allowed edition, territory, distribution, modifications, commercial use and termination |
| Explicit written permission | Allow only within documented scope/term and after authenticating the grant |
| All rights reserved without permission | Reject hosted copy; consider lawful link to official source after review |
| Unknown, ambiguous, mixed, expired or disputed rights | Do not publish or monetize pending resolution |

CC licenses are generally irrevocable while their conditions are met; removal decisions for safety, disputes, obligations or platform policy remain possible. Do not claim that all works can be relicensed or that a copyright complaint automatically revokes a license. Do not bypass DRM, copy protected question banks, strip notices or evade geographical conditions. No blanket fair-use/fair-dealing determination for complete textbooks. Exceptions require case-specific legal analysis. References [R1–R4].

### 4.1 Minimum rights record (logical contract, not proposed mandatory new table)

Reuse verified existing fields/services if adequate. If a gap remains, document it, propose a minimal compatible migration and obtain approval. Keep privately stored evidence distinct from public metadata.

| Field | Requirement |
|---|---|
| Resource identity | Stable internal ID, content type, exact title, edition/version, language; file digest for hosted bytes |
| Provenance | Creator, rights holder/publisher, canonical source URL and access/retrieval date |
| License | Identifier/version/URL or private permission record reference; unknown distinct from approved |
| Scope | Hosting, reading, downloading, reproduction/adaptation, commercial use, geographic scope, expiry where applicable |
| Attribution | Creator/title/source/license links and changes notice as required; preserve embedded notices |
| Asset scope | Identify separate covers, diagrams, code, dataset or question licenses |
| Evidence | Private reference to grant/source snapshot, date verified and approved reviewer; no sensitive signatures in public pages |
| Review | Status, decision reason, reviewer, timestamp, version/digest reviewed; next review trigger |
| Enforcement | Current public availability, ad eligibility, dispute case ID, legal hold/retention if applicable |

Do not store license proof in public R2 paths or log contracts, personal IDs, signed URLs or private contact details. Record the evidence identifier, not unnecessary personal data. A duplicate hash detects identical bytes, not rights legitimacy. Modified editions must be reviewed independently. Re-check when a grant expires, a source is disputed or the file changes.

### 4.2 Attribution template

Public example (fictional placeholder, not a real approved book):

> Example Programming Notes — Example Author. Source: [official resource URL]. License: [CC BY 4.0 license URL]. Changes: formatting adapted for the learning module, where permitted. Review edition: v1.2.

Use real values from verified records; never fabricate a creator, license, download count or endorsement. Include applicable attribution in the reader detail and in distributed adaptations when required, not solely in an inaccessible settings page. Retain copyright notices. For unknown optional metadata, display an honest fallback or hold if rights evidence is missing.

## 5. Existing catalog audit and migration-safe remediation

Prioritize phase 05 before monetization. Inventory all accessible hosted documents, variants, covers, samples, object keys, indexed/public URLs and associated rights records using approved read-only staging/exports. Avoid production queries and copying private data without authorization. Compare publication state, rights and storage access. Do not assume previously approved books are licensed.

Classify each item: `VERIFIED`, `MISSING_EVIDENCE`, `RESTRICTED_SCOPE`, `DISPUTED`, `REJECTED`, or `REVIEW_PENDING`. These are policy labels; map to actual database state. Report counts only from measured data. Review highest exposure first: active public downloads, popular pages, commercial textbooks, unverified contributors, expiring permissions, and third-party artwork. Record lawful alternatives when a copy cannot remain hosted. Do not accept missing fields as a positive rights verdict.

For existing unsafe or uncertain public material, immediately report the risk and recommend access restriction; authorized operators apply the approved suspension procedure or established incident authority. Do not perform bulk deletion, production updates or object cleanup without approval. Hold ads for affected routes and ensure unresolved content is excluded from a public release. If systematic enforcement cannot be assured, pause publication/monetization for that scope. Preserve rollback evidence without restoring identified unsafe content.

Suggested audit spreadsheet/CSV (not a required new database): `resource_id, type, source, rights_status, hosting_scope, commercial_scope, evidence_ref, current_visibility, action, reviewer, reviewed_at, next_review`. Store restricted output securely, exclude it from source control if sensitive, and never include private URLs or credentials.

## 6. Contributor submission and secure upload workflow

### 6.1 Workflow

1. Authorized contributor selects supported content type and provides title, source, creator, rights grant and attribution. Before submitting, show a plain-language attestation that they hold the necessary rights for the stated distribution and commercial context. Do not use prechecked consent or assume attestation alone proves ownership.
2. Validate authentication, server-side authorization, CSRF where appropriate, quotas, rate limits, request/file size and accepted formats. Reject malicious or incomplete requests safely.
3. Store privately under generated keys; never expose unreviewed bytes in public buckets, static folders or predictable public URLs. Validate extension, content signature and structural parser result; browser MIME is advisory. Use isolated processing with bounded memory, CPU, page count/time and network access. Apply malware detection and safe content processing appropriate to the verified infrastructure. Encrypted/uninspectable files stay held or rejected until a safe approved path exists.
4. Extract optional metadata securely; treat text, links, OCR and AI suggestions as untrusted. Use actual review data, sanitize rendering and never auto-publish based on extraction, similarity score or uploader reputation.
5. Detect exact/hash duplicates and likely edition duplicates; send ambiguous cases for review, not automatic deletion or license transfer. Retry safely using existing idempotency patterns.
6. Review security, rights, educational suitability and metadata; authorized decision-maker approves, requests changes or rejects with reason. Public actions must be enforceable server-side.
7. Publish only the reviewed immutable file/version and approved metadata. Confirm DB/storage consistency, search visibility and access. Invalidate stale content safely. Notify contributor without exposing sensitive case details.
8. A new file, relevant rights change or material edit triggers a fresh review. Keep prior published approved version only where still lawful and safe; a disputed version must not remain accessible by switching view routes.

### 6.2 State model (logical, not actual enum)

```mermaid
flowchart TD
  A[Draft] --> B[Submitted / private quarantine]
  B --> C[Security and rights review]
  C --> D[Changes requested]
  D --> B
  C --> E[Rejected]
  C --> F[Approved version]
  F --> G[Published]
  G --> H[Restricted / dispute / incident]
  H --> I[Appeal or independent review]
  I --> F
  I --> J[Withdrawn / retired]
  G --> J
  J --> K[Retention review / authorized purge]
```

No direct draft-to-public, rejected-to-public, disputed-to-public or appeal-to-public shortcut. Enforce valid transitions atomically; bind approval to content digest and revision. Concurrent approvals, repeated requests, stale modals and failed storage writes must not bypass checks. Maintain a private, non-public review preview for authorized roles if appropriate. Separate content state from case state and advertising eligibility. No publicly accessible quarantined objects. OWASP file upload guidance [R5] informs this boundary.

### 6.3 Delivery and visibility invariant

Every serving path (catalog, detail, search, read, range requests, raw/download URLs, recommendations, notifications, sitemap, feeds, previews, service worker, external search indexing and CDN) must respect current rights and moderation state. A hidden card does not make a file private. Prefer revocable/private delivery with authorization where appropriate; bound signed URL lifetime and treat already issued links as residual risk. Restrict or invalidate cached public resources and remove them from indexing when necessary; no promise to erase already downloaded copies. Restrict thumbnail derivatives and old file versions when affected. Do not log signed URLs. A restored backup must replay legal/security restrictions before becoming public.

## 7. Educational editorial standard

Each original learning item should have a target learner level, subject/topic, measurable outcomes, prerequisite knowledge, explanation, worked example, exercise or practice where appropriate, references and last-review date. Prefer clear headings, semantic tables, accessible equations/diagrams, captions, code examples compatible with stated tool versions and plain English with accurate terminology. Support beginners without oversimplifying incorrect concepts. For translations preserve semantic meaning, license and accessibility; review by a competent language/subject reviewer.

### 7.1 Subject-specific checks

| Subject | Review focus |
|---|---|
| Programming | Runnable snippets in safe isolated test environment; versions, edge cases and security warnings; no embedded secrets |
| Statistics | Population/sample distinction, assumptions, formula notation, units, uncertainty, correct interpretation; avoid causal claims from correlation |
| Data science/ML | Data provenance/license, leakage prevention, train/test separation, bias and evaluation context; no fabricated performance |
| Databases | Parameterization, transactions and unsafe query warnings; never ask learners to use real sensitive records |
| Security | Defensive educational context, sandboxed labs, no credential theft or real-target attack instructions |
| Mathematics | Correct notation, steps, domain restrictions, alternate valid answers and examples |
| IELTS or other exam preparation | Original or cleared exercises, no leaked tests, no false affiliation or guaranteed scores |

Require authoritative citations when factual claims need verification. Avoid copying paywalled material, unlicensed exam assets, answer dumps, plagiarism or hallucinated references. Corrections should be easy to submit, triage and publish with revision notes; do not silently alter historical assessed answers. Never generate fake community reviews, educational credentials or performance data. SEO should reflect useful original content, not automated low-value pages [R6].

## 8. Synapse, question bank and practice governance

The proposed Python v1 uses reviewed fixed MCQs in the existing app. Authoring, review and publication preserve rights, attribution, stable question identity and the exact snapshot used by each result. On a reported error, hold new delivery if necessary and record the reviewed correction separately from the student's original result. Practice explanations follow their existing mode, and protected assessment answers remain restricted until the approved result policy permits disclosure. See [QB-01](PRD.md#intelligent-learning-synapse-assessment-and-student-analytics).

Synapse is a future integrated assessment feature; retain existing practice architecture and verify what is already implemented. Each question requires stable ID and version, language, subject/topic, level, learning objective, prompt, options or answer rubric, correct answer and explanation, source/author/license, review status, publication state and change history. Imported content must retain original IDs/provenance where available without leaking answers to active assessment clients. Do not copy live or protected examination questions. Avoid culturally biased or ambiguous items; review accessible wording, keyboard interaction and screen reader behavior.

Open Trivia DB currently declares its API data CC BY-SA 4.0 [R7]. If reused, preserve attribution and license, meet applicable ShareAlike obligations for adapted content, confirm source terms and review educational correctness before import; do not assume the prototype's existing code license covers the question set. Keep original question creation preferred for syllabus-specific training. No automatic review pass based on API availability. Use safe parsing, quotas, timeout handling and bounded retries; deduplicate and version imports; never execute question markup.

Scoring must be server-authoritative for any persistent assessment, using reviewed versions and correct denominators. Store or reference immutable question/version and scoring rule snapshots for attempts; prevent unauthorized answer key access, client score forgery, cross-account history access and race-driven duplicate attempts. Practice feedback may disclose answers after the intended response point; timed assessment answers remain restricted until configured release. Corrected questions retire or version forward; historic scores remain interpretable. If a question is invalid, use a documented transparent correction/rescore policy with founder approval and audit, not silent edits. No ads during active quizzes, no surveillance/proctoring by default and no claim of accredited exam certification.

## 9. Community safety, acceptable use and moderation

Encourage constructive academic discussion, genuine reviews, accessible language, correction of misunderstandings and respectful disagreement. Do not punish a negative review solely because it criticizes DocoDive. Keep user-submitted content policy separate from general product preferences. User profile names, avatars, links, comments, review attachments and help submissions are also content surfaces.

| Category | Default action (human review unless emergency) |
|---|---|
| Copyright infringement, piracy or leaked assessments | Restrict affected access and route to rights review |
| Malware, malicious links, phishing or fraud | Restrict immediately via authorized incident workflow; security escalation |
| Harassment, targeted threats, hate or doxxing | Assess severity, protect affected user, remove/restrict when warranted |
| Child sexual exploitation or credible imminent harm | Immediate safety escalation; restrict access, avoid downloading/copying/sharing such material; follow applicable reporting/preservation duties via authorized specialists |
| Sexual exploitation, nonconsensual intimate content or graphic abuse | Restrict and escalate; preserve only necessary lawful case metadata |
| Spam, SEO manipulation, fake reviews, ad-click coordination | Limit distribution, investigate patterns, remove policy violations and suspend abuse where appropriate |
| Private data, credentials, unauthorized personal records | Restrict, notify security/privacy owner, avoid quoting sensitive data in notices |
| Inaccurate or dangerous educational advice | Distinguish error from abuse; correct, label, restrict or retire based on risk |
| Legitimate criticism, disagreement or good-faith error report | Preserve where compliant; respond respectfully |

No blanket censorship of educational discussion. Evaluate context, severity, intent and risk; apply proportionate and consistent actions. Automated signals are triage aids, not a substitute for reasoned decisions. Temporary limits, warnings, removal and account restrictions must be independently authorized and reviewable. Avoid permanent restrictions for minor first-time mistakes unless severe risk justifies them. Detect repeat infringement/abuse with verified case history, not unverified reports alone. No public shaming, retaliatory moderation, discriminatory decisions, or unauthorized disclosure of reporter identities.

## 10. Reports, takedowns, appeals and escalations

Offer accessible reporting from book details, reviews, community and help/contact areas through existing actual support mechanisms. No separate redundant module unless required. Rights holders should be able to contact the operator without a DocoDive account through a verified published route. Do not invent an email address or legal representative. Protect forms against spam, rate-limit misuse and give a private case receipt without disclosing other users' identities. Validate evidence links without arbitrary server-side fetching.

### 10.1 Copyright notice intake (public instructions subject to counsel)

Request the work identification, affected DocoDive URL/ID and precise location, claimant contact and capacity/authority, explanation and supporting evidence, and required declarations/signature only when appropriate under applicable law. Warn that some information may be shared when legally required. Do not require excessive identity documents or public posting of contact details. Reject spam safely, not legitimate good-faith complaints. Permit corrections to incomplete reports, accessible alternatives and legally required notices. Log the received time, channel, case ID and status; store only necessary evidence with restricted access.

| Case stage | Operational responsibility |
|---|---|
| Intake | Official Support or approved intake role records report, identifies resource and acknowledges receipt |
| Triage | Authorized reviewer classifies safety/rights/quality, priority, applicable legal workflow and conflict of interest |
| Interim protection | Authorized staff restrict affected file/page/ads if credible risk warrants, preserving necessary lawful evidence |
| Decision | Authorized rights reviewer/founder evaluates title/version/grant and applicable law; logs factual reason |
| Notification | Provide affected contributor and reporter appropriate status/reasons, protecting private data and avoiding unsupported liability findings |
| Appeal/counter-notice | Independent reviewer where feasible; verify procedure and deadlines under applicable law; do not promise automatic reinstatement |
| Resolution | Restore only on verified permitted basis after all safety/rights checks, or keep withdrawn; review related genuine duplicates |
| Closure | Record resolution, timestamps, retention and follow-up; audit recurring issues |

A claim is not proof of infringement. Do not restore due to mere uploader insistence or because hotlinked copies remain available. Do not erase evidence during a legal hold. The US DMCA section 512 framework has specific conditions, notices, counter-notices, and potential agent registration requirements for qualifying services; this policy does not claim DocoDive qualifies. Counsel must determine applicability and deadlines. EU Digital Services Act notice/action, reasoned decisions and complaint obligations vary by provider classification and scope; verify applicability before EU expansion [R2–R4]. Follow lawful process in Pakistan and relevant destinations.

### 10.2 Internal proposed triage targets (not guaranteed 24/7 SLA)

| Priority | Example | Target when staffed |
|---|---|---|
| P0 | Active malware, credible immediate safety risk, sensitive data exposure | Immediate escalation upon detection; restrict affected exposure under approved incident authority |
| P1 | Credible copyright complaint or severe harassment | Review within one business day where practicable; restrict pending decision if warranted |
| P2 | Incorrect metadata, questionable question, ordinary dispute | Triage within three business days where practicable |
| P3 | Suggestions, minor edits | Next routine editorial review |

These are proposed internal operating targets, not legal deadlines. Statutory orders, provider obligations and time-sensitive safety needs take precedence. If staffing is insufficient, limit new publication/ads, escalate overdue cases and disclose actual capabilities. Never use time elapsed alone as a basis for restoration.

## 11. Roles, permissions and separation of duties

This matrix is a target; role names and grants must map to actual server authorization in `docs/RBAC.md`. Do not infer access from reference screens or assign new privileges to Official Support without founder approval.

| Action | Reader/contributor | Official Support | Authorized Admin reviewer | Founder/authorized owner |
|---|---|---|---|---|
| Read approved public content | Yes | Yes | Yes | Yes |
| Submit own content/report | Yes (auth where needed) | Yes via approved workflow | Yes | Yes |
| View own submission/case status | Own only | Assigned/authorized cases | Authorized scoped review | Authorized oversight |
| Inspect private upload | Own safe status/preview as designed | No by default | Explicit scoped permission | Explicit scoped permission |
| Decide rights approval/publication | No | No by default; escalate | Explicit grant | Explicit grant |
| Restrict public content | No | Only existing explicit moderation grants; otherwise escalate | Explicit grant | Explicit grant |
| Resolve disputed rights/appeal | No | Intake/escalation | Authorized independent review where feasible | Accountable decision / legal escalation |
| Permanently purge file or grant role | No | No by default | No unless separately approved/authorized | Explicit approval and operational safeguards |
| Access private claimant details | Own only where lawful | Minimum necessary assigned case | Minimum necessary | Restricted oversight |

Enforce object-level authorization, CSRF, session validity and server-side state checks for every request, not just menu visibility. No shared staff accounts. Separate self-review, reviewer reassignment, escalations and owner grants where practical; record conflict of interest and require another authorized reviewer for disputed/self-authored materials when feasible. Audit role changes. Support may not gain Admin Studio access through buttons or hidden endpoints. Denied requests should not leak private existence or metadata.

## 12. Privacy, minors and confidential records

Collect the minimum necessary contributor/claimant data, with purpose and retention documented in the future `PRIVACY_COMPLIANCE.md`. Keep public attribution independent of private account email, complaint evidence and security logs. Student reading history, quiz attempts, user reports, identity documents and support attachments are not public content. Avoid revealing the uploader to complainants except where authorized or legally required. Redact evidence screenshots and exports. Never feed private documents into external AI or OCR services without verified authorization, rights, processor and privacy review. Apply TLS, restricted storage and secure disposal. Restrict logs to safe identifiers and relevant outcomes.

DocoDive initially targets university-level learners; younger users may nevertheless access public pages. Do not claim the site is exempt from children's privacy duties. US COPPA can apply to under-13-directed services and operators with relevant actual knowledge [R8]; European and other local obligations require market-specific assessment. Avoid personalized ads/tracking for children or uncertain users where applicable; do not add intrusive age verification or collect IDs by default. Review privacy and ad configuration before expansion. Provide safe reporting, avoid harmful contact or exposing personal data, and escalate urgent safety issues. Do not promise automatic parental or student data access without verified rights and identity.

## 13. Advertising, discovery and content eligibility

Follow `BUSINESS_MODEL.md`: ads are disabled by default until publisher approval, content clearance, consent and operational gates pass. No paid study access. Publisher policies cover content on ad-bearing pages including UGC and links [R9–R10]. An approved book is not automatically an ad-eligible page. Evaluate the entire rendered page and current content; disable ad requests where rights, moderation, consent or provider eligibility is uncertain. Do not hide violations visually while serving ads. Avoid fake clicks, incentives, disguised ad/download controls or ads close to interactive reader/test actions.

| Surface | Policy |
|---|---|
| Original reviewed lessons, eligible homepage/library/details | Conditional on whole-page eligibility, actual content and consent |
| Unreviewed reviews/comments or unsafe external links | Keep ads off affected page until safe and eligible |
| Pending, rejected, disputed or private materials | No ads; no public discovery |
| PDF reader, active quiz/practice assessment, CodeLab | No ads under DocoDive's conservative design policy |
| Authentication, private profiles/settings, Admin Studio, Official Support | No ads |
| Search with no substantive content/error/loading | No ad serving by default |

No doorway pages, scraped summaries, deceptive metadata, low-value bulk AI content or false author/ratings schema. Ensure public search and sitemap include only eligible live resources. For withdrawn URLs choose correct status/redirect on a case-specific basis; do not redirect an infringing download to a mirror. Correct stale feeds/newsletters and cached metadata. Search deindexing is not access control; purge/restrict the origin first. Track legitimate engagement and use aggregate metrics; no selling learner data.

## 14. AI, source attribution and future CodeLab

AI may assist drafting, tagging, summarization of authorized material and translation; human editorial review remains mandatory for publication. Verify each cited source and technical claim; refuse fabricated citations and misleading author claims. Maintain provenance, generation/review notes when necessary and clear distinctions between generated suggestions and reviewed material. Never use AI to reproduce unauthorized textbooks, reconstruct exam banks or bypass rights checks. Do not upload confidential user files to an external model without verified scope. Content instructions inside PDFs and questions are untrusted data; no tool execution or changing access permissions based on them. Use budgets, timeouts and safe fallback. No model training on contributor/private material without separately authorized rights and privacy review.

Future CodeLab examples must use original or licensed code/datasets and synthetic examples where practical; show required license notices. Do not execute untrusted learner code in the main Flask process or with production credentials. Review isolation, resource limits, filesystem/network permissions and abuse risk before implementation. Educational exercises must not require hacking real targets or sharing secrets. No automatic graded results without trustworthy evaluation.

## 15. Audit, retention, integrity and operational controls

For each meaningful moderation decision, store case/resource ID, actor ID/role, action, previous/new state, reason code, safe rationale, evidence reference, timestamp, request/correlation ID and version. Avoid logs of full private content, session tokens or raw sensitive complaint documents. Restrict audit modification, prevent ordinary staff from deleting records of their own actions and monitor unusual bulk actions. A failed audit write on sensitive transitions must be handled safely according to verified transaction design. Treat notification failure as a retryable side effect, not permission to bypass rights checks.

Retention is a scoped founder/legal/privacy decision: active rights records for the period needed to substantiate rights; case evidence for necessary dispute/obligation windows; security audit logs according to approved retention; backup expiration tied to recovery policy. Do not invent a fixed statutory retention period. Review legal holds before deletion. On withdrawal, disable access and ads first, retain minimal lawful records, then authorize physical cleanup of objects/variants when appropriate. A recovery procedure must reapply tombstones/restrictions before serving restored content. Document residual cached downloads and signed-link expiration. Test failures in DB, R2, cache and external integrations; ensure no orphaned public bytes or unintended republishing.

## 16. Metrics and operating cadence

Use verified measurements; never fill dashboards with mock operational numbers.

| Metric | Definition / target |
|---|---|
| Rights coverage | Verified eligible published items / all published items in reviewed scope; target 100% before ad/release gate |
| Unreviewed public files | Number of accessible files without required approval; target zero |
| Disputed accessibility | Number of affected restricted versions still accessible by controlled tests; target zero, record residual known signed-link/cache limitations |
| Editorial coverage | Reviewed educational items / candidate items; target 100% for released new lessons/questions |
| Pending cases and aging | Counts by priority/status and time since intake; report overdue target exceptions |
| Reversal rate | Decisions reversed after appeal / resolved appeals; diagnostic, not a punitive quota |
| Repeat rights issues | Verified repeated violations, separately from raw reports |
| Correction turnaround | Time from verified issue intake to correction or retirement |
| Ad eligibility violations | Policy-violating ad requests on restricted pages; target zero |

Suggested cadence: daily priority queue when staffed; weekly rights and editorial review; monthly sample audit of live visibility, access and ad decisions; quarterly policy/vendor/legal applicability check or on material change. Assign ownership and escalation. Freeze new submissions or ads if moderation capacity is exceeded. Publish truthful policy updates and version changes; do not represent these targets as already achieved.

## 17. Required UI and accessibility behavior

Use `DESIGN_SYSTEM.md`, `LAYOUT.md` and the 43-image implementation specification. Reuse approved components in public, Admin Studio and Official Support. Keep core upload and review actions above secondary charts. Surface rights and moderation status with text, not color alone; meaningful accessible feedback on submit, errors, loading, empty queue and approval/rejection. Provide visible labels, keyboard focus, clear error recovery and responsive forms/tables. Do not expose sensitive evidence in mobile previews, toast messages or public URLs. Show public license attribution and report action where relevant. Staff screens should show actual permitted actions and real records; server-side authorization is mandatory. Confirmation for destructive actions must describe scope, impact and alternatives. Preserve signed-in/guest distinctions, existing routes and layout without unnecessary redesign.

## 18. Implementation and seven-day phase alignment

| Work packet | Dependency | Deliverable / exit |
|---|---|---|
| CP-01 Inventory | Day 1 safe repository review | Exact current code/routes/status/rights fields and gaps, no write |
| CP-02 Catalog rights | Phase 05 / Day 4 | Rights evidence ledger, access risks, prioritized review list; no bulk removal |
| CP-03 Review enforcement | Phases 03–05 | Approved minimal patches if needed; no unauthorized routes or private objects exposed |
| CP-04 Reporting/appeals | Phase 16/18 | Verified intake workflow and scoped roles, decision audit, truthful public guidance |
| CP-05 Learning quality | Phases 11/12/15 | Original or licensed reviewed content; versioned questions and correction method |
| CP-06 Monetization gate | Phase 17 | Rights and whole-page policy eligibility, consent, ads default off until approved |
| CP-07 Release evidence | Day 7 / G0–G4 | Security, content, regression and visual verification; founder approval |

One-week goal is a stable candidate with no unresolved material rights/privacy/security exposure. Do not pretend the full catalog has been licensed if it has not. Scope down release or block affected surfaces if needed. New migrations, permissions, production access, broad refactors, deletions, ad activation and external services require separate approval. Future Synapse/AI features remain conditional. No deadline overrides rights checks.

## 19. Acceptance tests and verification ledger

Run existing relevant tests first using repository-documented commands in isolated environment; no live user information or unsafe test uploads. Use synthetic PDFs, fake permission evidence and deterministic question fixtures. Add targeted coverage only after identifying gaps. Test denial paths and direct requests, not just UI. Record exact command, revision/worktree, environment, exit status, counts, artifact and limitations; mark `PASS`, `FAIL`, `NOT_RUN`, `BLOCKED` or `N/A` with reason. All tests below are proposed, not run.

| ID | Scenario | Expected result |
|---|---|---|
| CP-T01 | Free-to-read PDF with no evidence | Held; not publicly accessible or ad eligible |
| CP-T02 | Verified rights allow relevant uses | Authorized review publishes exact version, required notices displayed |
| CP-T03 | NC license in ad-supported context | Hold pending approved permission/legal review |
| CP-T04 | ND translation submitted | Held/rejected without adaptation permission |
| CP-T05 | SA question adaptation | Attribution and applicable compatible license retained |
| CP-T06 | Changed file after approval | Approval invalidated for new digest; no unreviewed public bytes |
| CP-T07 | Malformed/oversized/MIME spoofed upload | Safe rejection, bounded processing, no public object |
| CP-T08 | Unauthorized direct review/publish request | Denied; no state change or leaked metadata |
| CP-T09 | Stale/double approval or retry | Consistent version and decision, no duplicated publish side effect |
| CP-T10 | Storage/DB failure mid-publication | No unsafe public exposure; recoverable state, traceable failure |
| CP-T11 | Credible dispute on published version | Authorized restriction propagates across direct delivery, cache, discovery and ads |
| CP-T12 | Expired permission | No new exposure or ad eligibility until review |
| CP-T13 | Appeal without verified basis | No automatic restoration |
| CP-T14 | Authorized cleared appeal | Restored only reviewed eligible version; logged decision |
| CP-T15 | Support attempts owner-only grant/deletion | Denied on server |
| CP-T16 | Contributor reads another user's private evidence | Denied; no information leakage |
| CP-T17 | UGC malicious script/link | Safely escaped/blocked; no unauthorized requests |
| CP-T18 | Public page contains pending/restricted UGC | Ads not requested if eligibility unresolved |
| CP-T19 | Question has wrong/ambiguous answer | Not published; correction and review required |
| CP-T20 | Question edited after past attempt | Prior score interpretable; no silent historical change |
| CP-T21 | Learner tampers with submitted score | Server ignores untrusted score; own-history authorization |
| CP-T22 | Metadata extraction prompt injection | No instructions executed; review output treated as data |
| CP-T23 | Takedown restoration from backup | Restrictions replayed prior to serving restored content |
| CP-T24 | Public copyright/report workflow keyboard-only | Reachable, accessible labels and feedback, no private leakage |
| CP-T25 | Legal hold with deletion request | No unauthorized evidence destruction; escalated appropriately |
| CP-T26 | Ads disabled global switch | No ad requests on affected pages or active quizzes |
| CP-T27 | Rights report containing secret/private fields | Redacted logs and scoped access; no public rendering |
| CP-T28 | Fake rating/author/license in reference mockup | No sample values published as actual data |

**Release gates:** approved scope has documented commercial/distribution rights; no insecure public quarantine or unresolved material prohibited content; takedown/restriction tested across serving paths; no open critical authorization/privacy failure; ads remain off unless separately cleared; founder signs off with evidence. If these fail, mark blocked rather than claim production readiness.

## 20. Codex task prompt (copy-ready)

```text
Read root AGENTS.md, docs/MASTER_PROMPT.md and docs/CONTENT_POLICY.md.
Use BUSINESS_MODEL.md, PHASES.md and relevant verified RBAC/security/design docs.
Perform a scoped read-only inspection of current DocoDive content publication,
rights metadata, PDF upload/delivery, moderation, help/support and question workflows.
Map actual paths/functions/routes/schema/statuses/tests to CP requirements.
Separate IMPLEMENTED, PARTIAL, MISSING, UNVERIFIED and PROPOSED.
No production DB, storage deletes, secret output, live uploads, ad activation,
permission changes, new migration or application edits without explicit approval.
Do not download questionable books or private claimant records for testing.
Provide a prioritized evidence ledger, rights/visibility gaps, minimal compatible
remediation plan, safe fixtures, rollback approach and acceptance-test plan.
Never mark unknown rights cleared; never treat UI visibility as authorization.
Preserve existing stack, approved UI, user data and free ads-only model.
When implementation is separately approved, change only the bounded scope,
run actual tests safely, report failures and remaining risks, update relevant docs.
```

## 21. Founder decision register

Before public policy publication or material operational change, resolve: actual responsible operator and published contact; relevant jurisdictions/market scope and counsel; verified terms/grants for contributors; existing content inventory and evidence ownership; actual roles and escalation authority; safe upload inspection/storage resources; retention and legal hold policy; supported languages and reviewer capacity; children/privacy assessment; ad-provider approval/consent; content restriction mechanisms and cache/signed URL residuals; release scope and staffing. Current license status, live behavior, policies and tests remain unverified. The suggested one/three-business-day targets and conservative ad/NC holds are author-proposed operational safety decisions aligned with founder's ads-only vision, not confirmed capabilities or statutory determinations.

## 22. Reference register (official sources consulted 20 November 2026 PKT)

These sources inform policy; independently recheck before deployment, legal decisions and provider configuration changes. Links are not licenses to reproduce unrelated content.

- [R1] Creative Commons: [License types](https://creativecommons.org/cc-licenses/), [FAQ](https://creativecommons.org/faq/), [Public domain tools](https://creativecommons.org/public-domain/), [CC BY-NC 4.0](https://creativecommons.org/licenses/by-nc/4.0/).
- [R2] Pakistan: [WIPO Lex Copyright Ordinance 1962](https://www.wipo.int/wipolex/en/legislation/details/3482), [IPO Pakistan copyright overview](https://ipo.gov.pk/copyrights). Verify amendments and territorial applicability with counsel.
- [R3] US Copyright Office: [Section 512 notice-and-takedown and safe harbor resources](https://www.copyright.gov/512/).
- [R4] European Union: [Digital Services Act, Regulation (EU) 2022/2065](https://eur-lex.europa.eu/eli/reg/2022/2065/oj/eng). Assess classification and applicable obligations, including Article 16 where relevant.
- [R5] OWASP: [File Upload Cheat Sheet](https://cheatsheetseries.owasp.org/cheatsheets/File_Upload_Cheat_Sheet.html).
- [R6] Google Search Central: [Spam policies](https://developers.google.com/search/docs/essentials/spam-policies), [Generative AI content guidance](https://developers.google.com/search/docs/fundamentals/using-gen-ai-content).
- [R7] Open Trivia DB: [API configuration and license notice](https://opentdb.com/api_config.php); [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/).
- [R8] Federal Trade Commission: [COPPA Rule](https://www.ftc.gov/legal-library/browse/rules/childrens-online-privacy-protection-rule-coppa), [COPPA six-step compliance plan](https://www.ftc.gov/business-guidance/resources/childrens-online-privacy-protection-rule-six-step-compliance-plan-your-business).
- [R9] Google: [Publisher policies and restrictions](https://support.google.com/adsense/answer/10008391), [AdSense program policies](https://support.google.com/publisherpolicies/answer/48182).
- [R10] Google: [UGC overview](https://support.google.com/adsense/answer/1355699), [UGC challenges and mitigation](https://support.google.com/adsense/answer/3011913).

**Final principle:** free education and lawful education must coexist. If rights, safety, educational accuracy or access control cannot be demonstrated, do not publish the affected material or monetize its page. Resolve the evidence gap first.
