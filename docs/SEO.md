# DocoDive — Search Engine Optimization & Organic Discovery

> **Version:** 1.0 | **Date:** 20 November 2026 (PKT)\
> **Status:** Proposed engineering and editorial policy; production implementation and founder approval pending.\
> **Canonical destination:** `docs/SEO.md`\
> **Product:** DocoDive, an independent ProgrammingPioneer educational platform.\
> **Audience:** Founder, Codex, developers, content editors, QA, Admin Studio and authorized operations staff.\
> **Business constraint:** Free education for students; revenue solely from policy-compliant advertisements. SEO must serve learners and never weaken safety, privacy, content rights or accessibility.

## 1. Purpose, authority and non-negotiable rules

DocoDive should be discoverable when a learner needs a trustworthy book, explanation, lesson, worked example or practice resource. Search acquisition should lead to a genuinely useful, accessible learning experience, not an advertisement landing page. Preserve the existing application and the approved 43-reference redesign while making eligible resources easy to discover, understand, navigate and maintain.

This specification is subordinate to safety, applicable law, explicit founder decisions, root `AGENTS.md` and `MASTER_PROMPT.md`. It elaborates `PRD.md`, `PHASES.md`, `DESIGN_SYSTEM.md`, `LAYOUT.md`, `CONTENT_POLICY.md`, `BUSINESS_MODEL.md`, `SECURITY.md`, `PRIVACY_COMPLIANCE.md`, `ACCESSIBILITY.md` and `CODING_STANDARDS.md`. The latest seven-day plan in `PHASES.md` defines the delivery sequence. Earlier PRD assumptions about unbuilt features, testing and premium services must not override verified repository evidence or the ads-only decision. Existing URLs, legal content, account workflows and actual data remain protected.

**Normative terms:** MUST means a mandatory condition for applicable scope; SHOULD means the default unless a justified, approved exception exists; MAY means optional. Policies are requirements, not claims about current implementation. `P0` is a release-blocking issue when applicable to the release; `P1` is a prioritized enhancement; `P2` is deferred work. A blocked feature can be withheld, rather than shipping unsafe behavior.

- No bulk URL or slug rewrite, framework replacement, search-index migration, paid SEO tool, tracking installation, third-party backlink campaign or production deployment without explicit authorization.
- No unauthorized PDF distribution, duplicate copyrighted content, keyword stuffing, cloaking, doorway pages, scraped summaries, fake reviews, bought links, artificial traffic, automated clicks or misleading metadata.
- No claim that Google will index, rank, show rich results or deliver revenue by a specified date. Search eligibility and business outcomes are separate from engineering acceptance.
- No exposure of private profiles, accounts, unpublished books, storage keys, tokens, support conversations, staff information, quiz responses, analytics identifiers or confidential exports.
- No new paywall, subscription, checkout, paid course or paid certificate to improve SEO or monetization. Denial of advertising consent must not deny education.
- No destructive action on the basis of an SEO audit alone. Withdraw/restrict content under `CONTENT_POLICY.md` and approved incident procedures; preserve evidence and auditability.

## 2. Evidence register and baseline discovery

### 2.1 Verified inputs and unknowns

| Source | Evidence or binding decision | Limit |
|---|---|---|
| Uploaded `Pasted text(20261119-183438).txt` | Windows path `D:\MY PROJECTS\PioneerDocoDive`; existing file inventory | Names only; not source code, runtime or Git tracking evidence |
| Existing engineering documents listed above | Approved direction and proposed policies: existing stack, UI stability, copyright, privacy-first processing and ads-only pricing | Local adoption and implementation of the proposed controls not established |
| Prior DocoDive project description | Flask/Jinja, TiDB-compatible SQL, Cloudflare R2, Brevo, public web app; earlier documentation described SEO, GA4, sitemap and structured data | Actual dependency versions, hosting, routes, integrations and active configuration require current local verification |
| Official Google Search Central and Web Vitals guidance in §22 | Search/discovery engineering recommendations | Cannot guarantee current site eligibility, indexing, ranking or traffic |

The intended public origin is `https://docodive.programmingpioneer.com/` per the project discussions. An earlier Render URL was `https://docodive-library.onrender.com/`. These are documented historical/public URLs, not proof of active hosting or correct redirect behavior. Verify the actual canonical origin, TLS, DNS, reverse proxy configuration, public aliases and deployment topology before changing any host handling. Do not assume that Render is the only host.

### 2.2 Existing file discovery map

All paths below occur in the uploaded tree. The listed inspection responsibility is proposed, not an assertion about file contents.

| Path | Inspect for |
|---|---|
| `seo.py` | Metadata helpers, URL generation, indexability rules, structured data, canonical behavior and sitemap utilities if defined |
| `app.py`, `account_routes.py` | Actual route map, public/private boundaries, redirects, status codes and error handling |
| `public_presentation.py`, `public_metrics.py` | Public page data, real statistics, visibility and metadata sources |
| `pdf_delivery.py`, `document_intelligence.py` | PDF authorization/delivery, headers, content rights and metadata validation |
| `learning_content.py`, `learning_tracks.py`, `learning_catalog/` | Stable subjects and lessons, editorial eligibility, navigation and content uniqueness |
| `templates/user/base.html`, `_site_footer.html`, `index.html`, `books.html`, `book_detail.html` | Server-rendered head/body metadata, title, description, canonical, social cards, internal links |
| `templates/user/_book_card.html`, `_featured_book.html`, `read_online.html` | Crawlable book links, preview URLs and reader-specific indexing boundaries |
| `templates/user/learning_directory.html`, `learning_hub.html`, `category_module.html`, `_structured_track.html`, `_lesson_base.html`, `_lesson_wayfinding.html`, `ielts_module.html` | Learning taxonomy, real topical pages, content hierarchy, breadcrumbs, next/previous links |
| `templates/user/user_profile.html`, `community_dashboard.html`, `leaderboard.html`, `reviews.html` | Intentional publication, privacy-safe content and moderation visibility |
| `templates/user/help_center.html`, `contact.html`, `privacy.html`, `cookies.html`, `terms.html`, `accessibility.html`, `community_guidelines.html`, `data_deletion.html` | Public trust information versus private request/result screens |
| `templates/user/400.html`, `401.html`, `403.html`, `404.html`, `429.html`, `500.html`, `503.html` | Correct HTTP status and error-page behavior |
| `templates/admin/`, `templates/team/`, `admin/` | Never-index staff routes, server-side access control and response/cache boundaries |
| `static/sw.js` | Cache invalidation, private-response isolation, update and fallback behavior |
| `docs/SEO_GUIDE_ROMAN_URDU.md` | Existing SEO guidance; inspect and reconcile, preserve useful instructions rather than duplicating or overwriting |
| `slug_backup_prod.json` | Historical slug evidence if authorized; inspect tracking/classification without exporting sensitive data or modifying it |
| `tests/test_seo.py`, `tests/test_public_presentation.py`, `tests/test_public_legal.py`, `tests/test_learning_discovery.py`, `tests/test_pdf_delivery.py`, `tests/test_pdf_routes.py`, `tests/test_storage_boundaries.py`, `tests/test_cookie_controls.py`, `tests/test_security_regressions.py` | Reuse existing tests and fixtures; inspect assertions and runner before adding coverage |
| `.env`, `.env.prod` | Configuration key names and environment separation only; never print secret values |

The contents of `docs/SEO_GUIDE_ROMAN_URDU.md` and the application source files were not provided for this document. Existing implementation, tests, Google property ownership and traffic statistics are unverified. Do not replace `seo.py` or add a parallel SEO system just because it has not been inspected.

### 2.3 Read-only discovery checklist for Codex

1. Confirm repository root, branch, worktree, dirty changes, `HEAD` and approved task scope; preserve ongoing redesign.
2. Inspect existing SEO guide, entrypoint, actual routes, includes/macros, URL builders and metadata sources. List route names and effective access checks; do not infer URLs from filenames.
3. Resolve canonical origin and aliases from approved configuration. Inspect environment key names only. Never contact production databases or storage for discovery unless authorized.
4. Capture a safe baseline in an isolated environment with synthetic or explicitly approved data: response code, final URL, redirect hops, HTML title, description, canonical, robots directive, schema types, language, content visibility, links and relevant headers.
5. Build a route ledger; sample every public template type, every private/staff surface, positive/negative content states and pagination/filter combinations. Record existing test commands and results.
6. If separately authorized, obtain read-only Search Console evidence and public HTTP samples from the live domain. Record date, deployed revision (if available) and provenance; no credential export or tracking change.
7. Report discrepancies, affected URLs, impact, severity, proposed minimal fix, evidence and rollout/rollback plan. Never interpret a file name as a successful test or completed feature.

## 3. Search strategy, audience and success measures

### 3.1 Product positioning

DocoDive connects digital reading, structured learning and practice for students, initially with emphasis on programming, statistics, data science and computer science. English-first content is compatible with eventual Urdu and other languages; translation is scope-controlled. Public resources should answer genuine learning questions, with clean navigation to related lessons/books and optional practice. Keep brand name consistent across the approved page design, site identity and metadata. Do not manufacture university partnerships, accreditation, endorsements, number of books, user counts or expert credentials.

| Intent | Suitable public destination when implemented | Learner outcome |
|---|---|---|
| Discover a subject | Curated Learning Hub or subject/category entry | Understand prerequisites and choose a learning path |
| Find a specific lawful book | Verified book-detail page for correct edition | Evaluate title, author, license and availability |
| Understand a concept | Original reviewed lesson with examples and references | Solve a real learning question |
| Practice knowledge | Eligible overview or static exercise explanation | Understand exercise scope; start safely |
| Find trustworthy platform help | Approved public help article or policy | Resolve a question without exposing private tickets |
| Navigate the brand | Canonical homepage and logical internal links | Find library, hubs and support quickly |

There is no need to create one page per keyword. Prefer useful topic clusters, one primary URL for equivalent content, distinct pages for genuinely distinct concepts, a manageable content inventory and periodic improvement. Search traffic should not be inflated by duplicate URL variants or unauthenticated views of private records.

### 3.2 Metrics and initial targets

Record baselines before selecting growth targets. Use aggregate, approved, privacy-safe measurement; combine Search Console with first-party operational telemetry only as permitted. No raw query logs containing identifiers or personal student data in reports. See §17 and `PRIVACY_COMPLIANCE.md`.

| Metric | Definition / interpretation | Proposed use |
|---|---|---|
| Eligible canonical inventory | Number of public canonical URLs satisfying rights, security, quality and status rules | Compare release manifests, detect accidental loss |
| Search impressions and clicks | Search Console counts for defined dates/property/search type | Discover trends by eligible content group, not exact visitor counts |
| CTR | Clicks / impressions, when denominator > 0 | Diagnose search snippets with sufficient sample size; no bait titles |
| Index coverage | Indexed eligible URLs relative to monitored eligible inventory | Investigate discrepancies; no assumption that every page must be indexed |
| Unexpected exclusions | Eligible samples with unintended noindex, wrong canonical, errors or unintended blocks | Engineering investigation; intentional exclusions are healthy |
| Successful learning actions | Aggregated, consent-compliant approved actions where measurable | Student usefulness, not engagement for its own sake |
| Core Web Vitals | p75 LCP, INP and CLS, by device and relevant URL groups | Target good thresholds in §15; mark missing field data unknown |
| Rights/visibility defects | Unintended exposure of restricted assets or private records | Zero known unresolved release blockers |
| Broken internal links | Unintended broken links in tested release inventory | Zero unresolved critical navigational failures |
| Revenue proxy | Eligible pageviews and provider-reported net earnings, only after approval | Financial planning per BUSINESS_MODEL; independent of rankings |

Compare equivalent periods and annotate holidays, exams, releases, content removals and campaigns. Search Console aggregates/anonymizes some data and reports may lag; sum of query rows may differ from headline totals. Do not treat sample rankings or CTR changes as proof of a causal effect. A site search query is not necessarily a search-engine query. No guaranteed traffic or earnings targets.

## 4. URL inventory, canonical origin and slug stability

Maintain a protected release inventory as data, not as assumptions in this document. Suggested ledger fields:

```text
route_name | template | path_pattern | actual_example_url | access_class
content_id_or_fixture | publication_state | rights_state | expected_status
canonical_url | crawl_policy | index_policy | sitemap_eligible
schema_types | locale | redirect_target | tested_revision | evidence | owner
```

No signed PDF query string, private user URL containing a token, real private object ID or confidential ticket identifier belongs in the ledger. Use safe fixtures and redacted examples. Record actual endpoint names only after inspecting the app. Export publicly indexable URLs separately if required; never publish a private route inventory.

- Use a stable, explicitly configured trusted origin when building absolute public canonical URLs, Open Graph URLs, sitemaps and redirect targets. Validate production configuration and proxy trust; never trust arbitrary request `Host`/forwarded headers to generate canonical destinations.
- Preserve existing public slug and ID mappings. Preferred future slugs should be meaningful, normalized, deterministic and stable; do not change existing ones merely for style. Distinguish different editions/translations as appropriate. Use database uniqueness and concurrency protection consistent with the existing schema; inspect collisions, casing and reserved paths first.
- Define one policy for trailing slash, casing and equivalent aliases based on existing routing. Normalize only confirmed equivalents; avoid loops, lost query semantics and accidental redirects of unsafe methods. Do not strip language, pagination or other parameters that change meaningful public content.
- For tracking parameters and equivalent sort/display variants, consider a clean canonical only where page content is materially equivalent. Preserve functional search/filter state for the user. Never canonicalize unrelated pages together.
- For a canonical public page, return a successful status and one consistent self-referencing absolute canonical unless a verified equivalence requires another target. Canonical is a signal, not an authorization control or ranking guarantee. Redirects, sitemap URLs, internal links and canonical declarations must agree.
- Never use canonical tags to make a private URL safe. Authorization and cache policy operate independently. Avoid canonicals pointing to `noindex`, blocked, redirecting, failed or retired targets. Do not set the entire site to homepage canonical.

**Existing URL migration protocol (approval required):** export a redacted old-to-new mapping, verify each old and new resource identity and rights state, check collisions/duplicates, stage one-hop redirects, test status and mapping before deploying, update internal links/canonicals/sitemaps and any language annotations in a coordinated release, monitor organic and operational errors, keep redirect mapping and rollback procedure. Permanent 301/308 for genuinely permanent public moves; temporary 302/307 for genuine temporary changes where appropriate. Do not redirect an unavailable or infringing book to an unrelated resource or mirror. Never mass-redirect errors to the homepage. Keep old URLs working as appropriate; Google notes that site-move redirects should generally be retained for at least a year. Confirm conditions with [site-move guidance](https://developers.google.com/search/docs/crawling-indexing/site-move-with-url-changes). No bulk migration is authorized by this specification.

## 5. Indexability, crawl controls and privacy boundaries

### 5.1 Page classification matrix

The entries below are page families from project evidence and planned capabilities, not a new endpoint list. Individual decisions depend on current implementation, rights and publication state.

| Page family | Access | Indexing target | Sitemap target |
|---|---|---|---|
| Homepage | Public | Eligible | Yes, canonical |
| Main library and curated subject/category pages | Public | Eligible if useful and populated | Yes if indexable |
| Published, rights-cleared book details | Public | Eligible if useful, accurate and canonical | Yes if eligible |
| Learning directory, published hubs, substantive individual lessons | Public where designed | Eligible after editorial approval | Yes if eligible |
| Public practice/assessment explanations | Public where designed | Conditional; no private attempts, answers or generated variants | Only approved static pages |
| Public help articles and important policy pages | Public | Eligible as appropriate; no ticket or personal data | Selected canonical pages |
| Public community posts/reviews/leaderboard | Public only by explicit policy | Conditional; default noindex for low-value, unreviewed or privacy-sensitive aggregate pages | Only deliberately eligible pages |
| Public profile page | Explicit publication and allowed fields only | Default noindex; exception requires privacy/content approval | Default no |
| Site search results, arbitrary filters, sort variations | Public if existing | Generally noindex for undesired variants; crawl strategy §9 | No |
| Useful pagination of public collections | Public | Conditional; page-specific canonical; crawlable | Normally curated canonical entries and individual resources, not arbitrary combinations |
| Reader UI/raw PDF/preview/download | Access as authorized | Default noindex for reader and file delivery; public PDF exception §10 | Default no |
| Login/signup/verification/reset/password recovery | Restricted actions; public forms as designed | Noindex; tokens protected | No |
| Account settings, history, favorites, uploads, notifications, progress, attempts | Authenticated and object-authorized | Never publicly index | No |
| Support request forms and result screens | Access according to workflow | Default noindex; private results never public | No |
| Admin Studio and Official Support workspaces | Staff authorization | Never publicly index | No |
| APIs, search suggestions, exports, signed URLs, internal tasks, health/diagnostics | Controlled | No public indexing, access controls as applicable | No |
| Draft, pending, disputed, rejected, removed, deleted content | Restricted by policy | Never indexable | No |
| Test/staging/preview deployments | Authenticated or isolated | Never public index | No |
| Error pages | Correct error status | Ineligible | No |

### 5.2 Mandatory precedence

Access control and rights/moderation status come before SEO. Use a single consistent publication eligibility decision shared by detail, discovery, recommendation, sitemap and metadata paths as far as architecture permits. Deny publication when required verification is missing. Never add a sitemap entry before rights and visibility are confirmed.

| Control | Appropriate use | Important limitation |
|---|---|---|
| Authentication and server-side authorization | Private pages, objects and staff resources | Required even when noindex or robots rules exist |
| HTTP status | True 404/410, 401/403, transient 503, successful public pages | Do not return 200 for genuinely missing content |
| Robots meta `noindex` | Publicly accessible HTML intended to remain out of search | Crawler must be able to read directive; not privacy protection |
| `X-Robots-Tag: noindex` | Non-HTML/file responses and other applicable delivery paths | Verify on actual final response; does not block access |
| `robots.txt` | Crawl/resource management for nonessential URL patterns | A disallowed URL may still appear as a URL-only result; not authorization and not a dependable deindexing mechanism |
| Canonical | Consolidate materially equivalent duplicate pages | Hint only; not a way to remove confidential pages |
| Search Console removals | Authorized urgent temporary search visibility response | Not permanent deletion or access revocation |

For already indexed public content that should be removed, serve correct status or allow a crawler to read noindex where appropriate. Do not simultaneously block crawling of a URL and expect its new noindex to be seen. For private, illegal or sensitive material, secure/restrict access immediately; never reopen a resource merely to allow a crawler to see a directive. Use deindex/removal actions as additional, separately approved steps. See §10 and §20.

**Response behavior:** 200 for actual eligible content (or valid intentionally nonindexed public forms/results); 404/410 for missing or intentionally removed public resources according to policy; 401/403 or existing secure login redirect/404 behavior for restricted operations; 429 for applicable rate limits; 503 for genuine temporary outages, optionally `Retry-After` where meaningful. Preserve existing method and authorization contracts. Never expose reason details that reveal private object existence. Do not serve a healthy homepage fallback under an arbitrary broken URL. Keep personalized and sensitive responses out of shared caches.

## 6. robots.txt, sitemap XML and discovery contract

Locate and inspect the actual `/robots.txt` and sitemap implementation and tests; route generation is possible even if no physical files exist. Validate both in the actual app and deployment. Do not create a static duplicate file that conflicts with an existing dynamic endpoint.

### 6.1 robots.txt

Serve the canonical host's `robots.txt` at the root with valid plain text and successful response. Define sensible rules for permitted crawlers and nonessential crawl paths only after inventorying real route patterns. Allow essential public HTML, CSS, JS and image assets needed for rendering. Avoid broad `Disallow: /` on production; do not use `Disallow` as a secret list of restricted paths. Rule changes require regression checks for public page renderability and no accidental blocking of noindex pages. Avoid treating a claimed crawler User-Agent as authenticated. Do not allow a special crawler route to bypass security, consent or content restrictions. Use appropriate rate limits based on measured resource impact, balancing legitimate access with availability. Sample sitemap discovery line (illustrative; verify actual origin and endpoint):

```text
User-agent: *
# Add only verified and reviewed crawl-management rules.
Sitemap: https://docodive.programmingpioneer.com/sitemap.xml
```

This example is not permission to replace the existing file. Staging must require authentication or equivalent isolation, not only robots instructions. Ensure production and staging settings cannot be accidentally exchanged. Inspect actual robots output and validate rule syntax, encoding, host, availability and rendering accessibility. For a staging deployment outside public DNS, avoid generating links to it from production. Do not expose personal records to demonstrate a noindex test.

### 6.2 Sitemap

Generate XML from verified index-eligible, canonical, successful public resources only. Include correct, absolute HTTPS locations escaped for XML. Ensure paths and case match actual links. No secrets, sessions, redirecting URLs, arbitrary searches, private content, pending uploads, deleted books, unsigned metadata for withheld materials or temporary object URLs. Verify each class with representative fixtures, including transitions from approved to withdrawn. Sitemap generation must be query-bounded, deterministic and resilient; cache only safe public data with policy-aware invalidation. If the database is unavailable, do not return a fabricated empty successful sitemap that falsely represents mass removals; use the existing safe last-known-good policy only if rights/visibility freshness is guaranteed, or a proper temporary failure response. For safety-critical withdrawals, stale sitemap entries are unacceptable; access revocation is independent and immediate.

Use `lastmod` only if based on a genuine significant content update, not today's date on every request. Do not add fake update frequency or priority; Google ignores `changefreq` and `priority`. Split by content type or size only when measured need or standard limits justify it. Google documents a maximum of 50,000 URLs or 50 MB uncompressed per sitemap; use a sitemap index referencing accessible valid files if exceeding either. Keep single canonical URL per resource per applicable locale. HTML and XML must agree on the canonicals. Sitemaps help discovery but do not guarantee indexing.

## 7. Page head, metadata, snippets and social previews

Preserve `templates/user/base.html` and existing metadata helper architecture. Inspect actual block/macros and `seo.py`; derive a clear ownership rule (one head source, per-page explicit overrides). Use server-rendered Jinja content; do not depend on client JS to fix a broken canonical or noindex. Ensure one coherent title, description when appropriate, canonical, robots directives, language, social preview and structured data. Tests should parse rendered HTML and response headers rather than count substrings in templates alone.

| Metadata item | Rule |
|---|---|
| `<title>` | Distinct descriptive title, real subject/book title and readable brand context; no keyword repetition or rigid length claims |
| Description | Useful factual summary of this page; no invented rights, free-download availability, ratings, or promotional guarantees |
| Headings | Primary informative heading aligned with content, well-structured sections; no hidden keyword text |
| Canonical | Absolute verified canonical URL; no token, host injection or incompatible page |
| Robots | Route/content-state decision; ensure header and meta do not conflict inadvertently |
| `lang` and direction | Actual document language; accessibility and locale behavior match |
| Open Graph | Consistent factual title/summary, canonical URL and approved share image using stable public URLs |
| Social cards | Accurate preview; no confidential data or unlicensed covers; supported fallback assets |
| Images | Meaningful alt text for informative images; decorative images use appropriate empty alternatives |
| Update dates | Actual substantive revision times with editorial provenance; no synthetic recency |

**Illustrative editorial drafts (not live metadata):** Homepage — `DocoDive | Free Educational Books & Learning Resources`; a genuine lesson — `Python Variables: Types, Assignment and Examples | DocoDive`; an actual catalogue page — `[Verified Book Title] — [Author] | DocoDive`. Adapt existing approved branding and language. The visible page must fulfill the promise. Google may generate a different title link or snippet; fixed character counts are editorial heuristics, not eligibility rules. Avoid obsolete meta-keywords strategy. Do not add deceptive urgency such as supposed limited-time free textbooks.

**Implementation safety:** Escape untrusted text and attribute values using the existing Jinja environment. Serialize structured data with a safe JSON encoder suitable for script context; do not construct JSON by concatenating user input or mark strings safe. Test quotes, Unicode, control characters, hostile markup and `</script>` payloads. Only allow expected URL schemes and approved host sources for canonical/social URLs. Never emit user name, email, session ID, support text or signed URLs in public metadata. Cache only public, nonpersonalized head data. Ensure mobile and desktop versions convey the same primary content and indexability.

## 8. Public page and component SEO requirements

Keep approved layouts and component placement as governed by `DESIGN_SYSTEM.md` and `LAYOUT.md`. SEO is about semantic structure and discovery, not replacing the design. Existing public pages may render data conditionally; verify each route and state. Screenshots and reference images are design evidence only, not search eligibility or data evidence.

| Surface | Required public content and behavior | Avoid |
|---|---|---|
| Homepage `index.html` | Clear brand/learning purpose, genuine links to library/hubs, curated useful categories, server-rendered primary content, factual visible stats if verified | Repeated promotional blocks, fake numbers, fake reviews, hidden SEO text |
| Library `books.html` | Useful category/context, accessible links to book details, stable pagination, filter state, accurate availability | Empty listings indexed in bulk, indexable combinatorial filters, links only available on hover |
| Book detail `book_detail.html` | Real title, author where known, edition/language/subject as verified, useful original summary, accurate rights/access, link to permitted reader or source | Unauthorized copying, fake ISBN, misleading download button, raw signed storage URLs in metadata |
| Quick preview and cards | Preserve corresponding canonical detail links, accessible fallback, safe public preview data | Indexable transient modals, duplicate pages created for each UI state, fabricated metadata |
| Learning directory/hub | Logical prerequisites, scope, course/lesson progression, accessible next steps and verified topic links | Thin topic permutations, headings-only placeholders marked indexable |
| Lesson and practice explanation | Original educational purpose, worked examples, references and revisions, links to related lessons/resources | Unlicensed course copying, answers to private quiz attempts, exact duplicates across languages |
| PDF reader `read_online.html` | Accessible navigation and accurate document availability; direct learner access only as licensed | Exposing private assets or making the canvas the only discoverable page content |
| Community/reviews | Genuine permitted public content, moderation and links with suitable relationship annotations | Review farms, exposure of account identifiers, fake ratings and engagement |
| Public help and policy pages | Current truthful information, accessible navigation, verified owner/contact route, unique real purpose | Duplicated policy pages, exposing actual tickets or internal notes |
| Error/empty states | Helpful recovery links, correct status, preserve keyboard and mobile access | False successful status on missing resources, empty indexable doorway pages |
| Signed-in reader/admin/support | Maintain normal authentic workflows and noindex/security boundaries | Public share links containing secrets, analytics on private fields |

For book edition duplicates, do not merge different editions simply because titles match. Compare identifier, author, edition, publisher, language and rights evidence. Unknown fields remain absent or clearly unknown. Content moderation status must be reflected consistently in cards, search, full views, sitemap, structured data and recommendation feeds. Do not expose a withdrawn document through alternate URL or cached snippet.

UI behavior must maintain actual anchors with `href` for discoverable navigation. Buttons belong to actions. Existing AJAX search and quick preview may remain enhanced by JS; ensure real detail and collection links are accessible without relying solely on script callbacks, scrolling events or clicking a heading. Follow approved accessibility requirements and fallback behavior. Do not render a different search-engine-only version of the site.

## 9. Internal linking, navigation, pagination and site search

Use a coherent information architecture: home → library/learning directory → curated topic → real book or lesson → useful related content, with predictable breadcrumbs where beneficial. Links should use descriptive, concise text that identifies the destination. Footer links provide trust information and navigation without excessive keyword-heavy links. Use the approved UI for navigation; no separate crawler-only menu.

- Validate every internal link type after redesign, including top navigation, book cards, related books, learning sidebars, lesson wayfinding, breadcrumb, footer and QR/share destination as implemented. Preserve old public destinations and deep links. Avoid links to unapproved assets, private profiles or dead-route placeholders.
- For real paginated listings, preserve stable crawlable page URLs and normal anchor links to relevant pages or next/previous pages. Each meaningful page should normally use its own canonical rather than blindly canonicalizing all pages to page one. Do not create indexable pages beyond the last valid page. Infinite scroll can enhance real pagination; search engines should not need to trigger scroll JS to find all resources. Avoid full-list loading in every request.
- Separate curated landing pages from arbitrary filtering. Use a small allowlist of useful public subjects/languages when justified by real content. General site-search query pages, arbitrary filter combinations and sort variants are not intended ranking pages. Bound request parameters, normalize verified equivalents and handle invalid/duplicate combinations appropriately. Introduce noindex or crawl restrictions only after testing impacts on existing indexed URLs, discoverability and resource usage; see §5. Do not block the only crawl path to a legitimate book or lesson.
- Preserve safe parameter semantics; never place session tokens, private identifiers, full search histories or personal email addresses in shareable URLs. A search phrase may contain personal data; redact or omit it in telemetry. Encode query parameters safely. Prevent open redirects and unbounded filter explosion. Avoid arbitrary parameter-based canonical construction.
- Internal product search must filter by rights, publication and object visibility at the server before returning results, counts and suggestions. External indexing and internal search are distinct. Optimize existing SQL/search paths only with measured evidence and existing indexes; no external search engine dependency without approval.
- User-provided outbound links should use appropriate `rel="ugc"` or `nofollow` according to trust policy; commercial/paid links use `sponsored` or suitable qualifying markup. Keep editorial links to relevant authoritative resources naturally linked. Verify any outbound moderation, allowlisted protocols and accessibility. No paid backlinks, reciprocal link schemes or mass submissions.

## 10. PDF, copyright and document discovery

DocoDive's library must be a lawful discovery system. `CONTENT_POLICY.md` governs authorization to store, display, index and redistribute educational resources. A license to read or distribute may not imply commercial-use permission, full-text indexing, visual-cover reproduction or translation. Open-access, educational use, web availability or free-of-charge access do not automatically grant rights. Verify applicable conditions, including attribution, noncommercial restrictions and no-derivatives rules. Do not publish documents with unknown or disputed rights.

**Default policy:** Public search discovers eligible HTML book-detail and learning pages, not raw storage objects, reader sessions or ephemeral download URLs. Keep the reader and file delivery nonindexed by default; preserve actual eligible legacy PDFs until an approved audit decides treatment. This proposed default must be reconciled with prior indexing evidence and existing legal access to avoid unintended loss of legitimate traffic. No bulk deindexing is authorized.

| Document state | Required search/delivery behavior |
|---|---|
| Verified rights-cleared published resource | HTML metadata eligible if quality and visibility permit; bytes served only per verified grant |
| Link-only permission | Link to rights holder's lawful source if permitted; do not mirror or claim DocoDive hosts the file |
| Public file indexing exception | Document rights/consent and business reason; use stable approved URL; verify serving headers, metadata, no secret; approve individually |
| Unknown/pending/rejected | No public detail data revealing restricted content; no sitemap, previews or raw bytes; private quarantine as applicable |
| Disputed/withdrawn | Restrict actual access across every delivery path; revoke/invalidate appropriately; correct public links and sitemap; approved deindex workflow |
| Personal/staff attachment | Strict authorization, short-lived scoped delivery where appropriate, noindex and no shared cache |

When a file is publicly accessible but intended not to appear in Search, use the correct `X-Robots-Tag` on the actual delivery response, including relevant final URL/redirect behavior; test both complete and partial responses where supported. `robots.txt` at the app host does not control a separate object-storage host. A canonical HTTP `Link` header can consolidate non-HTML duplicates such as PDFs when justified and technically supported; it does not replace rights checks or access revocation. Never include signed R2 URLs in sitemap, metadata, analytics, public logs, search console examples or reports. Verify authorization on direct, range, preview and download endpoints. Ensure CDN and service worker cannot serve removed/private documents following authorization or rights changes. Restrict public bucket access as required by `SECURITY.md` and inspect actual R2 host and caching config.

**Rights withdrawal playbook:** authorized reviewer establishes state → stop public serving and revoke relevant capabilities → remove sitemap and discovery/recommendation entries → apply correct public status and cache policy → verify app/CDN/R2 paths and search snippets using safe evidence → where appropriate, founder-authorized Search Console temporary removal request and permanent serving/indexability change → document case and resolve only after approved review. Search removal alone cannot make a publicly accessible file private. Do not reveal sensitive dispute details in public SEO metadata. If legal preservation is required, retain appropriately protected evidence rather than publishing it.

## 11. Structured data and rich-result eligibility

Prefer a small validated JSON-LD set generated from actual public content and existing helpers. Use Schema.org semantics to describe real data, and separately evaluate whether a type is currently supported or eligible for Google's search features. Valid schema does not guarantee a rich result. Do not install a dependency solely to emit JSON-LD; use a safe existing serialization mechanism. Preserve valid existing markup; consolidate duplicates safely.

| Page/entity | Candidate markup after inspection | Conditions |
|---|---|---|
| Canonical homepage | `WebSite`; truthful `Organization` where appropriate | Correct canonical identity, real logo and contact/identity details only |
| Topic hierarchy | `BreadcrumbList` | Matches meaningful navigation and visible page structure; valid positions and URLs |
| Genuine book detail | `Book` | Real name, author/edition/language/ISBN when verified, stable URL, authorized image; unknown values omitted |
| Genuine book reviews | `Review` / `AggregateRating` | Only if eligible under current Google rules; real visible ratings, count and reviewed entity; no zero-review star markup or copied external averages |
| Original educational article | Appropriate `Article`/`BlogPosting` where actually applicable | Visible author, real dates, reviewed content and legitimate images |
| Actual structured courses | `Course` / eligible course list semantics as applicable | Real course titles, providers and content; verify required feature-specific fields and scope before use |
| Other learning or help resource | Semantic markup only if accurately describes content | Do not promise special search appearance; avoid irrelevant or unsupported feature markup |
| Private or nonpublished content | No public searchable markup | Do not expose internal data even if a page is marked noindex |

Google's specialized Book Actions feed has program-specific eligibility and feed requirements; ordinary `Book` markup is not equivalent to enrollment in that program. Verify current feature guidance before proposing it. Do not rely on old examples of FAQ, HowTo, sitelinks search boxes or other changing rich-result features; consult the current [search gallery](https://developers.google.com/search/docs/appearance/structured-data/search-gallery), and keep unrelated/obsolete markup out of new work. Never represent DocoDive as an accredited institution without evidence. Avoid fake `Product` pricing/offers for free educational material or fabricated certification claims.

Validate using rendered-source tests, JSON parsing, Schema Markup Validator for semantics and Google's Rich Results Test for supported features. Search Console enhancement reports, where available, provide external evidence after crawling. Fix required-property errors on applicable features, record optional missing fields honestly, and do not invent values merely to remove warnings. Test user-written metadata for malicious string escaping. Ensure JSON-LD matches visible content on desktop and mobile, including title, rating counts, published dates, availability and language. A blocked or private page must not embed hidden confidential data for search engines.

## 12. Content architecture and editorial workflow

Follow people-first content rather than quotas for word count, keyword density, AI output or time on page. The first content clusters should reflect actual maintained resources and the founder's academic focus. Example priorities below are proposed topics, not claims of existing lessons or measured search demand.

| Cluster | Curated overview | Example lesson/exercise ideas |
|---|---|---|
| Python programming | Beginner-to-advanced path | Variables, loops, functions, lists, error handling, small exercises |
| Statistics | Mathematical foundations | Descriptive statistics, probability, distributions, sampling and inference |
| Data science | Analysis and reproducibility | Data cleaning, exploratory analysis, plots, model evaluation, basic projects |
| Computer science | Core concepts and prerequisites | Algorithms, data structures, SQL, operating systems, networks |
| Software engineering | Practical development foundations | Git, testing, accessibility, secure coding and project structure |

Choose topics based on actual gaps, curriculum relevance, real learner questions and approved aggregate Search Console evidence. Do not invent volume figures, demand forecasts or competing sites' metrics. A content page needs a specific learner objective, accurate explanation, appropriate difficulty, working examples/reference, human review, accessible formatting, truthful author/reviewer information as appropriate, release date and revision provenance. Cite official docs and openly licensed sources where relevant. Examples must be tested or clearly illustrative. Review factual accuracy and rights separately. Link naturally to a small set of useful prerequisites, next steps and eligible library resources. Do not create low-value keyword variants, scraped book summaries or fake city/university landing pages. Avoid identical lessons under multiple hubs; use canonical resource reuse and contextual links when possible.

### 12.1 Editorial record (proposed, adapt existing schema)

```text
content_key | locale | content_type | learner_objective | owner/reviewer
source/provenance | rights_evidence_ref | revision | review_state
publication_state | approved_canonical_path | last_substantive_update
accessibility_review | related_resources | correction_workflow
```

Keep private rights evidence and reviewer records separately protected; do not add public personal metadata merely for SEO. Do not create all fields as new columns automatically: inspect actual data model, reuse existing equivalents or implement scoped changes through approved design/migration. Public dates must reflect meaningful revisions. Editorial states: draft → review → approved eligible/public → revised or restricted/withdrawn as applicable. Failed rights or quality review keeps a page out of public discovery. Unverified placeholders in the redesign are not publishable simply because they look like lessons. Review any material usage of generative AI: factual verification, rights, code/examples, disclosure where appropriate, human accountability. No scaled AI pages for ranking, automated content spinning, fabricated sources or impersonated expertise. Correct errors visibly where needed.

### 12.2 Community and learning safety

User-uploaded descriptions, reviews and posts are untrusted. Apply moderation, rights checks, safe rendering, spam prevention and public-field policies prior to indexing. No fake reviews, user-reputation exploitation or hidden paid placements. Question bank public explanations may be discoverable when lawful and editorially approved; never publish private attempt data or active assessment keys. Preserve legitimate educational alternatives and corrections. `CONTENT_POLICY.md`, `SECURITY.md` and `PRIVACY_COMPLIANCE.md` override search demand. No page should imply a book has permission when that evidence is absent.

## 13. International and multilingual SEO

English-first remains the approved strategy; do not duplicate the complete site by country/language simply to target search traffic. Use one stable website/account system. Add genuinely translated and reviewed Urdu, Arabic or other versions when content, UX, rights and support readiness justify it. Proposed language path design (e.g., a locale prefix for new translations) requires confirmation against existing URL architecture. Existing English URLs should stay intact unless an approved migration is necessary.

- Use distinct stable URLs for genuine language versions, accurate `lang` and appropriate text direction, visible language switcher, translated navigation, titles, descriptions and main content. Do not force redirects based solely on IP/browser language; keep explicit user choice. Do not serve only hidden JS-selected text variants on one URL when separate search discoverability is needed.
- If alternate locale URLs are implemented, use reciprocal `hreflang` annotations including self-reference and optional `x-default` where meaningful. Each alternate points to a canonical, eligible, successful page for an equivalent resource. Use valid language/region codes; do not create alternates for nonexisting translations. Avoid canonicalizing every genuine translated page to English. Keep alternate annotations consistent across the affected set and respect rights restrictions by territory.
- Translate meaningful educational content, not just navigation. Review human quality and subject terminology, Unicode, long text, mathematics and code display. I18n follows `ACCESSIBILITY.md` for keyboard, RTL, responsive layout and assistive technology. Never expose unavailable content to a territory just because it has a language alternate. Keep language preference data minimally processed and private where relevant.
- Do not add country doorway pages, fictitious local addresses or location-based claims. Real audience growth should come from relevant learning content and genuine educational outreach. Document actual rollout jurisdictions with privacy/commercial-rights approval. No cross-border tracking expansion without privacy review.

## 14. Frontend, JavaScript, mobile and rendering SEO

Existing Flask/Jinja server-rendering is a sound architectural basis if verified. Preserve it. Render primary public page heading, meaningful body content, eligible links and essential metadata in the initial HTML whenever feasible. JS may enhance previews, search, tabs, loading and reader interactions, but should not be the only discovery path. Avoid requiring bot-specific rendering logic, shadow sites or hidden text. Validate rendered versus raw HTML on a representative browser and permitted crawl sample. Ensure helpful public content is visible through normal user interactions; consent or ad slots must not hide it. Keep actual private content secured during rendering, not just hidden by CSS.

Mobile-first indexing makes mobile content parity important; do not omit substantive public content or valid schema on small screens. Preserve the approved 43-reference desktop/mobile design, semantic landmarks, readable typography and touch/keyboard usability. Use proper viewport setting; prevent horizontal overflow and layout shifts. Use real links, accessible controls and fallbacks when JS fails. Avoid blocking access with ads, install prompts, newsletter modals or full-screen consent banners; consent must still be understandable and effective. Follow `ACCESSIBILITY.md` for responsive zoom, reflow, focus and reduced motion. Validate at the documented viewport set, including narrow mobile, tablet and desktop; screenshot evidence must show real data from approved fixtures. Keep loading/error/empty states truthful. No private data in snapshots or public browser error logs.

Inspect the service worker and public cache rules. Version assets under existing conventions and verify cache updates. A cached shell must not mask 404/403 or stale/withdrawn content as healthy public pages. Do not cache authenticated or signed-url responses in shared storage. Do not require a worker install before public links work. Validate both fresh and returning browser sessions against safe fixtures.

## 15. Performance, Core Web Vitals and infrastructure

Target the following good field thresholds, measured at the 75th percentile on relevant mobile and desktop traffic where reliable field data is available. These are targets, not current measurements or ranking guarantees. See official [Web Vitals guidance](https://web.dev/articles/vitals) and [Search Central](https://developers.google.com/search/docs/appearance/core-web-vitals).

| Metric | Good target | Focus |
|---|---:|---|
| Largest Contentful Paint (LCP) | ≤ 2.5 seconds | Server latency, hero and above-fold content |
| Interaction to Next Paint (INP) | ≤ 200 ms | Responsive interactive controls and main-thread work |
| Cumulative Layout Shift (CLS) | ≤ 0.1 | Reserve dimensions, images, fonts, asynchronous cards and ads |

Do not use Lighthouse scores as proof of field CWV compliance. Synthetic lab checks diagnose regressions; field data such as CrUX/Search Console requires actual eligible traffic and sampling over time. If there is insufficient field data, mark unknown. Record version, route, viewport, network/device profile, cache state, fixture size and test repetitions; compare equivalent baseline/release candidate. Use consistent tools already present; adding monitoring or paid services requires approval. Do not change telemetry consent requirements to obtain more performance data.

### 15.1 Optimization priorities

- Measure before tuning: inspect TTFB, server queries, rendering waterfall, image dimensions, scripts, long tasks, font load and layout shifts. Investigate actual bottlenecks with trace evidence. Database query optimization must preserve parameterization, visibility and transactional semantics; evaluate bounded pagination, N+1 patterns and indexes using safe nonproduction data. No production load test without approval.
- Size/encode approved cover and hero assets appropriately, provide responsive image candidates, dimensions/aspect ratio and fallback, prioritize genuine LCP image appropriately. Lazy-load below-fold content; do not lazy-load the main LCP image blindly. Avoid duplicating full PDFs on homepage. Preserve rights and alt text.
- Reuse design tokens, local font and icon assets and existing CSS/JS load order. Avoid adding an SPA framework, generic optimization bundle or rewriting all styles without evidence. Limit unused/duplicated assets and unnecessary synchronous JS; use progressive hydration/enhancements where appropriate. Debounce/cancel stale search requests, preserve keyboard interaction and bounded server input.
- Respect cache scope. Public asset cache may use versioning and appropriate lifetime; public HTML caching is safe only if there is no personalization, token or stale rights state issue. Private pages and sensitive files cannot be cached publicly. Validate CDN/proxy and service worker behavior. Compute accurate headers in the actual server/proxy; avoid duplicate conflicting headers.
- Optimize third-party script budget; optional analytics/ads remain off without consent and provider approval. Reserve non-shifting ad space only on allowed surfaces; do not insert empty huge placeholders or ads above primary education. Test ad-disabled and consent-rejected behavior. No ad script must block learning.
- Handle failures gracefully with correct status and no mass empty/successful fallback. Configure retries and timeouts with bounded backoff as appropriate. Avoid aggressive crawl blocks as a substitute for capacity planning. Track significant public 5xx/429 spikes and verify legitimate crawl accessibility separately from abuse prevention.

## 16. Advertisements, trust signals and SEO boundaries

Ads are the only planned revenue source; not a justification to maximize indexable pages or impressions at the expense of the reader. `BUSINESS_MODEL.md` defines ad policy and conditional placements. `CONTENT_POLICY.md` controls legal inventory, `PRIVACY_COMPLIANCE.md` controls consent and data collection. Ads remain off until approval, rights, privacy and deployment prerequisites pass. Do not add Google tags, CMP, ads.txt entries or ad accounts based solely on this file. Existing tag presence and active status must be verified. Any required changes to ads.txt must use actual approved publisher IDs, network guidance and the approved domain; never invent IDs.

| Placement | SEO/UX rule |
|---|---|
| Homepage, library, eligible book details | Conditional only; do not obscure learning/navigation or mimic download controls |
| Original reviewed learning content | Preferred eligible area if policy and consent allow; reserve appropriate space |
| PDF reader, active quizzes, CodeLab | Ads disabled by project policy |
| Authentication, account-sensitive areas, Admin Studio, Official Support | Ads disabled; no sensitive event targeting |
| Empty, error, thin, pending or disputed content | No advertisement activation |

No incentivized clicks, own-ad clicks, fake impressions, click exchanges or deceptive placements. Paid links are not an SEO growth tactic. Primary content and free access remain usable without any ad or analytics service. Public privacy, cookies, terms, accessibility, content rights/contact and help information must be accurate. Clear editorial provenance, genuine authorship and real moderation can support trust; fake badges, credentials, brand claims and inflated counters cannot. Do not assert approval or compliance without evidence.

## 17. Search Console, analytics and measurement workflow

### 17.1 Search Console setup and access

First discover whether the founder already has a verified property for the canonical host. Inspect existing docs and deployment verification mechanisms before creating another property or changing DNS. A Domain property covers the selected domain and its protocols/subdomains; a URL-prefix property covers the exact prefix, useful for isolating DocoDive from other ProgrammingPioneer projects. Founder decides scope and retains ownership; grant least privilege for required analysis, use MFA where available, never copy verification/credential values into Markdown or Git. DNS changes, permission grants, verification-file modifications, new properties, sitemap submission, index requests, URL removals and production changes require appropriate explicit authorization. This specification does not grant it.

When authorized, verify canonical production property and report date; read Search performance, indexing, sitemap, Core Web Vitals, enhancements where available, security issues and manual actions. Sample representative URLs with URL Inspection, recording user-declared and Google-selected canonicals where available, indexed vs live-test results and reasons. The live inspection tool does not prove indexing or future ranking. Submit only validated canonical sitemap URLs as separately authorized; request indexing sparingly for meaningful eligible changed pages, not bulk automated polling. Google's general Indexing API is not a generic fast-indexing API for educational pages. Do not submit private URLs or use API quotas to force a search ranking. Track issue resolution and date, without treating a temporary report delay as proof of failure or success.

### 17.2 Privacy-safe measurement

The previous project description mentions GA4; actual tag deployment, configuration, operator ownership, active data and consent behavior have not been verified. Follow `PRIVACY_COMPLIANCE.md`: optional third-party measurement and advertising requests are denied until proper consent and other approvals. Rejection and withdrawal remain effective across reloads/navigation. Children/sensitive contexts have additional safeguards; no behavioral marketing or sharing private learning profiles. Do not track passwords, OTP, raw search queries with personal data, ticket content, uploaded file contents, signed links, private quiz answers or account identifiers in SEO analytics. Strip/sanitize page URLs, titles and event payloads; verify automatically collected fields and vendor processing. GA4 data must not contain prohibited personal information. No new tags or consent providers without approval.

Suggested event names are conceptual, not verified current contracts: `public_content_view`, `eligible_resource_open`, `public_learning_start`, `public_navigation_error`. Use coarse content families or approved public IDs only where justified; no high-entropy identifiers, fingerprints or sensitive join keys. Reuse verified existing events rather than creating duplicates. Document source, purpose, consent status, retention, data category, aggregation and testing. First-party necessary operational logs have a different purpose and retention policy; do not mix them with marketing tracking. `public_metrics.py` may have existing counters; verify actual meanings, event deduplication and bot/invalid-traffic handling rather than equating downloads with visitors.

### 17.3 Reporting cadence (proposed)

| Cadence | Activity |
|---|---|
| Each release | Route ledger diff, critical HTML/HTTP checks, sitemap/robots validation, privacy and rights tests, performance sample |
| Weekly | Review aggregate Search Console trends, critical coverage/security/manual-action notices, broken links and eligible content priorities |
| Monthly | Editorial accuracy/rights review, meaningful content refresh, grouped CWV trends, operating cost/organic usefulness report |
| Incident-driven | Investigate sudden loss, exposure, incorrect directives, rights removal, outages or spam; follow §20 |

Use a dated redacted report showing actual period and evidence availability. Do not present a ranking estimate, third-party authority score or hypothetical traffic as actual results. If Search Console is unavailable, list it as pending instead of inventing numbers. No recurring automation is implied by this document.

## 18. Growth and authority-building strategy

A sustainable organic strategy focuses on genuinely useful lessons, accessible explanations and lawful books. Prioritize correctness and usefulness over arbitrary publishing quotas. Coordinate founder-approved outreach with universities, instructors, student groups and open educational resource communities; do not fabricate relationships or exploit another website's reputation. Offer shareable resources such as reviewed worked examples, study guides, public learning paths and legal resource annotations. Earn links naturally because content is valuable. Use transparent attribution and contributor credit. Do not buy links or spam forum comments, class groups or emails. Consent and unsubscribe requirements apply to any newsletter; no scraped email lists. Do not target students with sensitive profile-based advertising.

**Roadmap, not a guarantee:**

| Horizon | Proposed focus | Exit evidence |
|---|---|---|
| 20–26 November 2026 | Preserve current SEO, eliminate release blockers, verify canonical/visibility/rights/metadata/navigation, document actual baseline | Release gates and test ledger; no ranking promise |
| Next 30 days after stabilization | Select useful content clusters, verify first reviewed learning resources, measure real discovery problems, establish editorial cadence | Quality/rights approvals and valid public links; external metrics if available |
| 90 days | Improve meaningful public hubs and internal linking, fix measured indexing/CWV issues, expand responsibly as capacity allows | Reviewed content inventory and dated comparative evidence |
| 2027 onwards | Expand learning, Synapse public educational discovery, legitimate multilingual coverage and community outreach based on demand/capacity | Product/privacy/rights/accessibility gates and founder-approved scope |
| Through 2030 | Scale infrastructure and editorial process only when real growth justifies it | Cost and reliability trends, verified operations and sustainable student value |

No automated bulk content publication, ranking guarantees, fixed traffic forecast, paid premium features or costly replatforming. The project should retain a curated catalogue and learning experience, not become a search-engine-first content farm. Consider AI-search visibility through standard crawlable, helpful and accurate content rather than promising special markup or prompt tricks. Consult current official guidance before any search-feature-specific changes; no fabricated mentions or machine-targeted hidden phrases. Search systems evolve; revise verified requirements under change control.

## 19. Seven-day delivery plan, dependencies and release gates

Use the canonical `PHASES.md` schedule, 20–26 November 2026. This SEO work contributes chiefly to **Phase 15 (Original content and SEO)**, with dependencies on Phase 05 (rights), Phase 12 (Learning Hubs, where applicable), Phase 16 (privacy/legal), Phase 20 (accessibility), Phase 03 (backend regression), Phase 04 (security), Phase 08 (testing), Phase 09 (performance) and Phase 17 (ad readiness). It does not replace those phases or authorize all work. Prioritize preservation of existing functionality during the ongoing redesign. Phase 15 baseline is P0; new editorial/localization/advanced search features remain conditional/deferred.

| Day | SEO scope | Required evidence |
|---|---|---|
| D1 · Fri 20 Nov | Read-only discovery: route inventory, baseline, actual SEO guide and tests, canonical origin, worktree safety | Redacted baseline and unknowns; G0 safe environment |
| D2 · Sat 21 Nov | Public UI redesign preservation: HTML head, existing URL links, library/lesson/detail states, mobile navigation | Representative public route comparison and visual/functional evidence |
| D3 · Sun 22 Nov | Admin/Support isolation and content approval/withdrawal flow impacts | No public leakage; role boundaries and deletion rights tests |
| D4 · Mon 23 Nov | Rights/publication, secure PDF delivery, robots/index exclusions, cache, redirect and error status regressions; accessibility | Positive and negative cases; urgent blockers resolved or scope held |
| D5 · Tue 24 Nov | Verify current sitemap/metadata/schema/search tests, docs, baseline CWV lab checks, approved Search Console read-only workflow if accessible | Reproducible test report and release readiness; G1–G3 |
| D6 · Wed 25 Nov | Conditional Synapse MVP public overview eligibility and safe learning links; otherwise fix current blockers | Core gates already passed; no new private data exposure |
| D7 · Thu 26 Nov | Freeze candidate, rerun critical SEO checks, compare old/new URL inventory, document external unknowns, request founder approval | G4 decision; no automatic deployment |

G0–G4 retain the definitions in `PHASES.md`. Search Console access, field CWV and external ranking are not evidence that can be guaranteed within a week. Missing external verification must be documented, not replaced with a false measurement. Critical public route regressions, wrong canonical origin, private data leaks, broken content withdrawal and unsafe third-party tags are release blockers when applicable. If time is insufficient, preserve the current production version and hold risky features, request founder guidance on narrowed scope; do not disable security or skip necessary tests to satisfy a date.

## 20. Incident response, maintenance and change control

### 20.1 SEO incident triage

| Symptom | Inspect before action | Safe response direction |
|---|---|---|
| Sudden decline in impressions/clicks | Date range, property, release timeline, indexing/page status, affected content families, seasonality and report lag | Diagnose before changing content; avoid mass rewrites or claims of penalty without evidence |
| Public pages excluded unexpectedly | HTTP status, robots, canonical, noindex, rendered content, navigation, sitemap and actual inspection data | Fix verified cause in staged candidate; retest; consider authorized reinspection |
| Wrong host selected or redirect loops | Canonical origin config, aliases, proxy/HTTPS and old/new mapping | Correct verified consistent mapping; avoid broad redirect rule experimentation in production |
| Private/draft/withdrawn resource discovered | Authorization, visibility state, alternate delivery paths, cached responses and logs | Treat as security/privacy/content incident; restrict access immediately under approved procedures, preserve evidence, consider removal request |
| Mass 404/5xx after redesign | Routing and slug map, actual failure cause, dependency logs and deploy revision | Restore correct route or rollback approved release; do not mask outage with 200 homepage |
| Spam or manual-action alert | Security, content/UGC policy, real Search Console alert and change history | Fix exact cause, remove abusive content under policy, founder-approved review request if applicable |
| Ad/analytics tag appears on restricted page | Consent state, role/page, tag loader and cache | Disable optional processing using approved safe control; invoke privacy incident response if needed |

Write an incident record with exact times, affected resource classes, revision, evidence, containment owner, severity, data exposure assessment, remediation, residual risk and approved communications. Never include secrets or raw private tickets in shared reports. Follow `SECURITY.md`, `CONTENT_POLICY.md` and `PRIVACY_COMPLIANCE.md` for incident response/legal obligations. For search-related emergencies, use Google Search Console temporary removals only when authorized and appropriate; the current documented duration is about six months, so permanent serving/indexability action is still necessary. Do not rely on crawling delay to protect confidential material.

### 20.2 Deployment and rollback

Use existing repository and worktree rules. Document baseline SEO manifest and candidate manifest, protected URL mapping and tests. No unreviewed DNS, canonical host, route/slug, sitemap serializer, storage ACL, cache key or tag configuration changes. Prefer small independently reversible commits when authorized; separate SEO behavior changes from broad visual edits. Have a restoration plan for code, configuration, redirects and sitemap metadata. Never roll back a security/copyright restriction to republish removed content; restore only safe compatible configurations. If a migration or provider change is involved, follow approved database/deployment/disaster-recovery process, not this SEO document alone. Monitor after release only through authorized tools and accounts; record actual deployment evidence rather than assuming it from a merge. No production changes are authorized here.

## 21. Automated checks, manual QA and Codex action contract

### 21.1 Existing tests first

Read `tests/test_seo.py` and related public, learning, PDF, storage, security, cookies, and error regression tests. Establish the actual runner and fixtures before recommending commands; do not mandate pytest, install dependencies or run tests that contact production. Use isolated disposable configuration and synthetic or approved sanitized data. Confirm no outbound live email/ad/analytics calls, production SQL writes, destructive bucket operations or use of `.env.prod`. Inspect current assertions for coverage, then add narrowly scoped tests to existing organization if authorized. Preserve test reliability; don't weaken tests to hide failures. Actual repository tests have not been executed in drafting this document.

### 21.2 Acceptance matrix

Each applicable requirement below needs a recorded result (`PASS`, `FAIL`, `BLOCKED`, `NOT RUN` or `N/A` with rationale): tested revision, route/fixture, expected vs observed, evidence, owner and follow-up. P0 failures block the affected release scope; external checks may be blocked by ownership/data/time and must be clearly separated from controllable engineering gates. No fabricated screenshot, HTTP result or Google report.

| ID | Priority | Verification / expected result |
|---|---|---|
| SEO-01 | P0 | Confirm actual repository root, revision, scope and isolated test environment; no production writes or secrets in reports. |
| SEO-02 | P0 | Reconcile existing SEO guide and helpers; inventory actual route names rather than inventing new routes or replacing working components. |
| SEO-03 | P0 | Verify approved HTTPS canonical origin and legitimate host aliases; reject arbitrary Host/forwarded-host input in canonical and redirect generation. |
| SEO-04 | P0 | Compare existing public URL inventory with candidate; preserve intended routes and slug identity; report every approved exception. |
| SEO-05 | P0 | Verify old/new URL mapping where changed: correct destination, one-hop permanent redirect for permanent moves, no loops or unrelated targets. |
| SEO-06 | P0 | Ensure eligible canonical HTML pages return a successful status and consistent canonical metadata with safe absolute origin. |
| SEO-07 | P0 | Missing, removed and temporarily unavailable resources return intentional status codes; no soft-404 homepage fallback or leaked diagnostics. |
| SEO-08 | P0 | Verify public/private route and content-state matrix with anonymous, reader, admin and support fixtures; no authorization bypass via alternate links. |
| SEO-09 | P0 | Private accounts, staff views, attempts and support records do not appear in public HTML metadata, previews, sitemap, discovery or shared caches. |
| SEO-10 | P0 | Verify staging/test/preview isolation; no public indexable replica. |
| SEO-11 | P0 | Inspect robots.txt on canonical origin; successful plain-text response, valid rules, correct sitemap reference and no unintended production-wide block. |
| SEO-12 | P0 | Essential public content and rendering assets remain crawlable; bots do not receive privileged access. |
| SEO-13 | P0 | Sitemap XML validates and contains unique absolute canonical eligible URLs; no private, expired, error, redirected or arbitrary filtered URLs. |
| SEO-14 | P0 | Approved-to-withdrawn transition removes discovery entries and revokes access as required; no stale public metadata or asset access. |
| SEO-15 | P1 | Sitemap lastmod values are accurate where present; verify bounded generation and relevant size/count limits. |
| SEO-16 | P0 | Representative rendered public templates have meaningful titles, descriptions, heading, language and consistent canonical/robots settings. |
| SEO-17 | P0 | Metadata and JSON-LD survive hostile characters, Unicode and script-injection fixtures without unsafe HTML or invalid JSON. |
| SEO-18 | P0 | Social sharing metadata is factual, uses permitted public images/URLs and does not expose account/session information. |
| SEO-19 | P0 | Verify real navigational links to books, hubs, lessons and trust pages, including mobile links and keyboard interaction; no critical broken destinations. |
| SEO-20 | P1 | Validate stable collection pagination, correct meaningful page canonicals and bounded filter/sort behavior. |
| SEO-21 | P0 | Confirm site search, previews and recommendations enforce rights/publication and object visibility; no private query or identity disclosure. |
| SEO-22 | P0 | Verify actual PDF reader, preview, download, direct storage access and range responses against rights/access rules. |
| SEO-23 | P0 | Nonindexable file responses receive correct applicable X-Robots-Tag at actual serving origin; no raw signed links in sitemap/metadata. |
| SEO-24 | P0 | Validate rights evidence and original metadata for sampled published resources; withheld resources are not discoverable or served. |
| SEO-25 | P0 | Structured data parses, matches visible facts, omits unknown fields and never fabricates ratings, offers or credentials. |
| SEO-26 | P1 | Applicable supported structured-data types pass feature-specific validation, or unresolved eligibility is documented. |
| SEO-27 | P0 | Editorially released content meets rights, educational usefulness, accuracy and accessibility conditions; no spam/AI-generated doorway inventory. |
| SEO-28 | P1 | When localization exists, each actual translation has matching locale, canonical and reciprocal valid hreflang; no nonexistent alternates. |
| SEO-29 | P0 | Render representative pages on mobile/desktop, with fresh and returning browser sessions; no primary content hidden by broken JS or ads. |
| SEO-30 | P0 | Verify service worker and shared-cache isolation, withdrawn-resource freshness and correct failure behavior. |
| SEO-31 | P1 | Capture comparable lab performance baselines; document LCP/CLS evidence, interaction diagnostics and regressions against approved budgets. |
| SEO-32 | P1 | Obtain genuine field CWV when available; report insufficient data as unknown, not a passing or failing measurement. |
| SEO-33 | P0 | Ads stay disabled on protected surfaces and pending approvals; no deceptive ads, fake publisher IDs or interference with education. |
| SEO-34 | P0 | Optional analytics/ad requests remain disabled before appropriate consent; rejection/withdrawal persist and no protected fields are transmitted. |
| SEO-35 | P1 | When authorized and accessible, document Search Console property scope, dated indexing/performance samples and sitemap state; no unauthorized submission. |
| SEO-36 | P0 | Review existing test failures and critical SEO regression results; no weakened assertions or unsupported completion claims. |
| SEO-37 | P0 | Document impact of rights/SEO incidents, rollback plan, redacted evidence and required approver; no rollback restoring prohibited exposure. |
| SEO-38 | P0 | Final release report confirms applicable G0–G4 requirements, known blockers, residual risks and founder approval status. |

### 21.3 Evidence record and commands

Use the actual test runner discovered in the repository; examples below are diagnostic only and must be adapted to the approved isolated environment. Do not start production, run migrations or send requests to external vendors because this document includes examples. PowerShell Git commands are read-only; do not dump config or environment variables containing secrets.

```powershell
Set-Location -LiteralPath 'D:\MY PROJECTS\PioneerDocoDive'
git status --short
git branch --show-current
git worktree list
git rev-parse HEAD
Get-ChildItem -LiteralPath '.\tests' -Filter '*seo*'
Get-Item -LiteralPath '.\seo.py', '.\docs\SEO_GUIDE_ROMAN_URDU.md'
```

If the repository uses a different root/worktree, inspect that location rather than blindly entering the example path. Review the actual test runner, environment and fixtures before executing tests. Use the existing test suite and browser tooling for HTTP/DOM/schema snapshots. Avoid raw logs containing production data; never save authorization headers or signed URLs to visual or SEO reports. For each check store a concise evidence record:

```text
check_id: SEO-XX
revision: <actual commit / dirty-state note>
environment: <isolated environment>
route_or_fixture: <redacted safe example>
expected: <defined requirement>
observed: <actual evidence>
status: PASS | FAIL | BLOCKED | NOT RUN | N/A
severity: P0 | P1 | P2
owner: <responsible role>
artifact: <safe report path or reference>
next_action: <specific action, blocker or rationale>
```

### 21.4 Codex execution prompt

> Read AGENTS.md, relevant MASTER_PROMPT.md sections, PHASES.md, this SEO specification and the existing SEO guide. Perform a read-only inventory of actual routes, SEO helpers, templates, data visibility, PDF serving, sitemaps, robots, cache, analytics and existing tests. Record baseline URL and metadata evidence using safe fixtures. Identify conflicting requirements and distinguish implementation limits from search-engine observations. Propose a minimal-diff prioritized change plan by file, scope and acceptance ID. Keep the existing Flask/Jinja/TiDB/R2 stack, approved UI, public URL identities, current accounts and ads-only rules. Never expose credentials or private data or modify DNS, production infrastructure, search properties, live ad settings or bulk content without authorization. Implement only approved changes in the correct isolated branch/worktree. Run existing and targeted tests with safe configuration, produce redacted before/after evidence, record failures and unknowns, and update documentation without inventing results. Do not merge or deploy until the relevant founder-approved release gates pass. If blocked, report the exact cause and the safest next step instead of starting a rewrite or new project.

### 21.5 Definition of done

SEO release acceptance is a scope-specific engineering decision, not a promise of search rankings. All applicable critical requirements must have test evidence; unresolved P0 issues require remediation or exclusion of the affected scope. Known limitations including missing external Search Console access or field metrics must be clearly labeled. Existing SEO guide and this document must be reconciled without losing useful verified instructions. A public release requires applicable PHASES.md gates and explicit founder approval. Report actual changed paths, commands executed, results, evidence, remaining risks and follow-up. Update the route ledger and change record to reflect authorized changes; no fictitious historical records.

## 22. Official reference register and open decisions

References below support the search engineering guidance. Google search features and policies change; verify relevant current official pages before implementation or external submissions. External documentation does not establish DocoDive's implementation or provider approval. The project-specific requirements in this file deliberately distinguish conservative product policy from search-engine guidance.

| Ref | Official guidance | Use |
|---|---|---|
| R01 | [Google Search Essentials](https://developers.google.com/search/docs/essentials) | Eligibility fundamentals; no guarantee of inclusion |
| R02 | [Google SEO Starter Guide](https://developers.google.com/search/docs/fundamentals/seo-starter-guide) | Useful content, links, titles, navigation and core SEO |
| R03 | [Technical SEO for developers](https://developers.google.com/search/docs/fundamentals/get-started-developers) | Renderability, access and crawl checks |
| R04 | [Google spam policies](https://developers.google.com/search/docs/essentials/spam-policies) | Prevent abusive, deceptive and scaled low-value SEO tactics |
| R05 | [Helpful, reliable, people-first content](https://developers.google.com/search/docs/fundamentals/creating-helpful-content) | Editorial strategy and quality |
| R06 | [Canonicalization](https://developers.google.com/search/docs/crawling-indexing/canonicalization) | Canonical selection and duplicate pages |
| R07 | [Consolidate duplicate URLs](https://developers.google.com/search/docs/crawling-indexing/consolidate-duplicate-urls) | Canonical methods and consistent signals |
| R08 | [Robots meta and X-Robots-Tag](https://developers.google.com/search/docs/crawling-indexing/robots-meta-tag) | HTML/file index directives and handling |
| R09 | [Build and submit a sitemap](https://developers.google.com/search/docs/crawling-indexing/sitemaps/build-sitemap) | Sitemap eligibility and limits |
| R10 | [Redirects and Google Search](https://developers.google.com/search/docs/crawling-indexing/301-redirects) | Permanent/temporary moves |
| R11 | [Site moves with URL changes](https://developers.google.com/search/docs/crawling-indexing/site-move-with-url-changes) | Mapping, migration and monitoring |
| R12 | [JavaScript SEO basics](https://developers.google.com/search/docs/crawling-indexing/javascript/javascript-seo-basics) | Initial HTML, rendering and directives |
| R13 | [Faceted navigation](https://developers.google.com/crawling/docs/faceted-navigation) | Crawl management of filter combinations |
| R14 | [Pagination and incremental loading](https://developers.google.com/search/docs/specialty/ecommerce/pagination-and-incremental-page-loading) | Stable pagination and crawlable links |
| R15 | [General structured data guidelines](https://developers.google.com/search/docs/appearance/structured-data/sd-policies) | Accurate visible data and feature eligibility |
| R16 | [Search structured data gallery](https://developers.google.com/search/docs/appearance/structured-data/search-gallery) | Current supported Google features |
| R17 | [Book actions](https://developers.google.com/search/docs/appearance/structured-data/book) | Specialized book-feed requirements |
| R18 | [Review snippets](https://developers.google.com/search/docs/appearance/structured-data/review-snippet) | Real book reviews and rating eligibility |
| R19 | [Course list](https://developers.google.com/search/docs/appearance/structured-data/course) | Applicable course markup; verify current support |
| R20 | [International SEO overview](https://developers.google.com/search/docs/specialty/international) | Multilingual and regional planning |
| R21 | [Managing multilingual sites](https://developers.google.com/search/docs/specialty/international/managing-multi-regional-sites) | Language URLs and user navigation |
| R22 | [Localized page versions](https://developers.google.com/search/docs/specialty/international/localized-versions) | hreflang and reciprocal alternates |
| R23 | [Core Web Vitals and search](https://developers.google.com/search/docs/appearance/core-web-vitals) | Real-world experience targets |
| R24 | [Web Vitals](https://web.dev/articles/vitals) | Metrics, thresholds and p75 field assessment |
| R25 | [URL Inspection](https://support.google.com/webmasters/answer/9012289/) | Search Console inspection limitations and evidence |
| R26 | [Page indexing report](https://support.google.com/webmasters/answer/7440203) | Indexing status and intentional exclusions |
| R27 | [Removals tool](https://support.google.com/webmasters/answer/9689846) | Temporary search visibility action, not access revocation |
| R28 | [Core Web Vitals report](https://support.google.com/webmasters/answer/9205520) | Field measurements and URL groups |
| R29 | [Google page experience](https://developers.google.com/search/docs/appearance/page-experience) | Experience guidance; good scores do not guarantee high rankings |
| R30 | [Google generative AI search optimization guidance](https://developers.google.com/search/docs/fundamentals/ai-optimization-guide) | Helpful, crawlable content rather than speculative AI visibility tricks |

**Open decisions and verification backlog:**

- Actual live deployment and canonical host, redirect aliases, trust configuration and any older URLs still receiving legitimate traffic.
- Current implementation of `seo.py`, existing SEO guide, route inventory, sitemap/robots output, structured data and actual test results.
- Actual rights-cleared book and lesson inventory, legacy PDF indexing/hosting and publisher authorization evidence.
- Actual Search Console and analytics ownership/access, metrics, consent/tag behavior and external verification status; no data assumed.
- Baseline CWV, runtime performance, caching and service-worker behavior; approve any new infrastructure or reporting tools separately.
- Proposed index policy for public profiles/community, PDF delivery and localized content; audit actual historical behavior and obtain approval for any externally visible change.
- Founder approval for editorial capacity, phase scope, outreach, supported markets, ad activation and production release.

**Document change record:** v1.0 — initial SEO policy and release verification specification, 20 November 2026. Based on available project documents, the uploaded directory listing, established founder decisions and official search guidance consulted during preparation. No live application audit, source edits, Search Console submissions, analytics activation, external configuration changes or production deployment were performed.
