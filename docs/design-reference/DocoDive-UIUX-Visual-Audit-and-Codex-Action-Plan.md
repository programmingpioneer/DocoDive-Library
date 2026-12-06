# DocoDive — UI/UX Visual Audit and Codex Action Plan

**Canonical location:** `docs/design-reference/DocoDive-UIUX-Visual-Audit-and-Codex-Action-Plan.md`\
**Version:** 2.0 · 2026-11-20 · founder-review draft\
**Status:** Audit protocol and initial coverage ledger; no current application PASS/FAIL determined.\
**Coverage:** 43 reference boards (21 public, 15 Studio, 7 Support), retained routes, common components and functional/negative tests.

## 1. Executive decision and evidence boundary

The ongoing redesign is not independently verified. The purpose is to verify and finish the **approved existing design**, not commission a second redesign. The founder's current global product decisions (ads-only, free access, unified blue/white brand, protected Python lesson layout, phased integration) are binding. Read `AGENTS.md`, `docs/MASTER_PROMPT.md`, `docs/DESIGN_SYSTEM.md`, `docs/LAYOUT.md` and `UIUX_MASTER_PROMPT.md` before auditing the relevant slice. Preserve working feature/data/URL contracts. The old 15 November audit, retained verbatim in the appendix, describes a historical screenshot set and identified charts crowding out operational tasks; it must not be treated as a fresh finding. That screenshot set and current branch/runtime were not inspected in this drafting pass. No tests against the local or deployed app ran here.

The current uploaded reference ZIP was verified by SHA-256 and exact member paths against `LAYOUT.md`: `140c23432a930bcd8db6717d15e72e26c31cad32ac9c695269b23330009059e7`. Reference boards are concepts, not application evidence. All initial board statuses are `NOT_CHECKED`. Each composite board must be split into logical page states and compared to the real UI. Do not claim the source is compliant, complete or released on the basis of reference images, previous reports or this document.

## 2. Severity, evidence and acceptance decisions

| Severity | Meaning | Example | Required response |
|---|---|---|---|
| P0 blocker | Security, data loss, unauthorized access, unusable critical workflow | Support can perform owner action; upload/deletion broken; core control inaccessible | Stop affected release; preserve data; approve safe fix and retest |
| P1 major | Significant usability/function/accessibility/regression problem | Mobile primary CTA clipped; incorrect queue state; keyboard trap | Fix before affected release or explicit risk decision if safe |
| P2 moderate | Meaningful visual inconsistency or secondary issue | Inconsistent card rhythm; minor chart labeling issue | Prioritize within approved scope; document deviation |
| P3 minor | Cosmetic preference without material usability effect | Small spacing discrepancy | Backlog or approved deviation |

| Status | Evidence requirement |
|---|---|
| NOT_CHECKED | No current evidence; default |
| NOT_IN_SCOPE | Explicitly excluded future/unsupported capability; document reason and approval |
| IMPLEMENTED_UNVERIFIED | Source exists, no current runtime verification |
| NEEDS_WORK | Current reproducible finding with screenshot/test and severity |
| BLOCKED | Missing fixture, access, unavailable service or unresolved decision; name dependency |
| PASS | All applicable visual, interaction, data and authorization criteria for panel satisfied on recorded revision |
| APPROVED_DEVIATION | Founder explicitly accepts a documented difference; cannot waive security/legal constraints |

Only mark a board PASS when every required constituent panel has PASS or an approved applicable deviation. Future exclusions do not count as implemented. Distinguish visual acceptance, functional/security acceptance and release approval. Any unresolved blocker prevents affected release.

## 3. Audit setup and evidence capture

1. Read-only verify root/worktree, branch, `git status --short --branch`, `git rev-parse --short HEAD`, actual startup/test commands, existing fixture scripts and artifact layout. Keep current modifications intact. Inspect source before executing scripts. Confirm test/staging configuration is isolated from production TiDB/R2, mail and analytics; no real user actions or data mutations.
2. Verify reference ZIP hash and member names. Extract only safe allowed relative paths if required, enforce bounds, do not overwrite originals; crop board interior rather than device bezel, captions or presentation callouts. Assign `<board>-<panel>-<viewport>-<theme>` identifiers.
3. Discover actual routes, roles, templates, JS event handlers, data source, state transitions and relevant tests using the local repository. Use `LAYOUT.md` and its per-board contracts. Record actual role/fixture and supported capability. Preserve active states and guest handoff.
4. Capture baseline from normal application routes with deterministic disposable fixtures; record revision, date/time, browser/version, CSS viewport, DPR, zoom, theme, route, fixture and network conditions. Wait for real fonts and assets, not arbitrary fake success. Capture initial viewport, full page and key overlays/empty/error states. If baseline does not exist, record why rather than invent one.
5. Compare reference crops and baseline/after captures side-by-side at comparable viewports. Use automated image diff only as a signal, with reasoned masks for dynamic content; no fixed universal pixel threshold. Review geometry, hierarchy, content wrapping, typography, alignment, interaction and visibility. Report deviations in terms of user impact, not subjective score alone.
6. Fix only approved NEEDS_WORK issues in small changes; recapture affected/shared surfaces and rerun targeted tests. Verify no unrelated source or config changes. Fresh integrated tests and release gates follow.

### 3.1 Required viewport, theme and state matrix

| Coverage | Required checks |
|---|---|
| Every supported logical page | Desktop 1440 and mobile 390 CSS px captures (or designated closest reference counterpart), normal state, affected variants; capture real action results |
| All affected components and routes | 320, 375, 393, 480, 768, 1024, 1280; wide 1920 and 3840 where relevant; landscape and 200% zoom |
| Theme | Light/dark on representative and materially distinct states; validate contrast separately; system preference and persistence; no unexplained theme flash |
| Interaction | Hover/focus/active, keyboard, disabled, pending, validation, empty, no results, error/retry, permission denied, expired session, long content |
| Device concerns | Safe-area padding, soft keyboard, drawer/modal scroll, back navigation, slow network; only bounded table/code scroll, no unintended page overflow |
| Browsers | Use existing supported browser matrix; representative Chromium, Firefox and WebKit where feasible; record blocked unavailable tests |

No fixed screenshot height is proof of responsive behaviour. Check computed overflow, focus order, tap/click behavior, actual form submission, server response and reload persistence. Charts can be high priority on Overview/Tracking/Reports; on operational pages ensure the primary task is reachable without chart-induced scrolling wherever viewport/content allows.

## 4. Reference coverage and page-by-page acceptance ledger

The following table is the initial audit backlog (not runtime findings). Detailed desktop/mobile compositions and constituent panels are duplicated here from the latest layout only to allow standalone review. Populate one row per panel during Codex execution. The release guard is the minimum functional test, not the complete security audit.

### U01 — Account settings

- **Archive path / board size:** `Userweb/DocoDive Account Settings Dashboard.png` · 1199 × 1312
- **Constituent panels:** Desktop account dashboard and mobile settings overview
- **Source obligations:** Profile rail and identity card. Account fields, password/security, preferences, privacy, connected accounts and deletion sections. Confirm supported settings and providers against existing handlers.
- **Desktop layout:** Profile/identity rail left; heading, account summary and grouped account/security/preferences/privacy/deletion sections in main. Put destructive actions in separate panel, not ordinary save row.
- **Mobile/tablet layout:** Identity summary then settings section list; individual sections expand or navigate, actions wrap; deletion requires a separate confirmation.
- **Release guard:** Do not enable connected providers or security toggles without valid handlers; preserve recovery and deletion workflow.
- **Evidence required:** actual route/template, permission scope, fixture/state, desktop and mobile screenshots, action/negative tests and any deviations in ledger. Status: unverified.
- **Audit action:** Compare the actual permitted routes and named panels; execute the release guard with safe fixtures and capture both successful and denied/error outcomes where applicable. Record real handlers and test evidence.
- **Initial audit decision:** `NOT_CHECKED` — no current screenshot, source or test evidence attached to this row.

### U02 — Public sign-in and registration dialogs

- **Archive path / board size:** `Userweb/DocoDive Authentication UI Showcase.png` · 1448 × 1086
- **Constituent panels:** Desktop sign-in dialog and larger create-account dialog over dimmed home. Separate mobile sign-in and registration
- **Source obligations:** Brand header, close control, segmented sign-in/create-account switch, password visibility, remember-me, recovery link, verification submission, legal links and provider buttons. Preserve existing field contract and enabled providers.
- **Desktop layout:** Centered auth dialog over dimmed current page; brand/title and login/register switch, labeled fields, recovery/remember controls, submit, legal links and enabled provider row. Registration can be taller with internal scroll.
- **Mobile/tablet layout:** Full-height or bounded dialog with visible close/back, correct mobile keyboard behavior and inputs; no obscured submit.
- **Release guard:** Preserve existing return URL, verification and error states. Guest modal and standalone auth use same form contract.
- **Evidence required:** actual route/template, permission scope, fixture/state, desktop and mobile screenshots, action/negative tests and any deviations in ledger. Status: unverified.
- **Audit action:** Compare the actual permitted routes and named panels; execute the release guard with safe fixtures and capture both successful and denied/error outcomes where applicable. Record real handlers and test evidence.
- **Initial audit decision:** `NOT_CHECKED` — no current screenshot, source or test evidence attached to this row.

### U03 — Book detail tabs and review composer

- **Archive path / board size:** `Userweb/DocoDive Book Details Tab Showcase.png` · 1536 × 1024
- **Constituent panels:** Three mobile panels for Reviews, Related Books and Write a Review bottom sheet
- **Source obligations:** Cover/metadata header, two-by-two primary actions, metadata strip, underlined tabs, review cards and related-book cards. Review sheet has rating, text, submit and close controls.
- **Desktop layout:** Use U17 desktop details shell; reviews and related tabs below core metadata/action area, reviewer composer adjacent/in dialog.
- **Mobile/tablet layout:** Cover/title block → compact 2×2 actions where readable → metadata strip → scrollable accessible tabs → tab body. Review composer as bounded bottom sheet with stars and text.
- **Release guard:** Review rating, text, owner/edit/delete scope, close and submit; show empty/invalid/server errors.
- **Evidence required:** actual route/template, permission scope, fixture/state, desktop and mobile screenshots, action/negative tests and any deviations in ledger. Status: unverified.
- **Audit action:** Compare the actual permitted routes and named panels; execute the release guard with safe fixtures and capture both successful and denied/error outcomes where applicable. Record real handlers and test evidence.
- **Initial audit decision:** `NOT_CHECKED` — no current screenshot, source or test evidence attached to this row.

### U04 — All categories

- **Archive path / board size:** `Userweb/DocoDive Categories Responsive UI Mockup.png` · 1536 × 1024
- **Constituent panels:** Desktop category directory and mobile category list
- **Source obligations:** Illustrated hero and search, topic chips, icon/count/arrow cards, lower browse CTA. Desktop multi-column cards become readable mobile rows.
- **Desktop layout:** Illustrated directory hero + search → topic chips → multi-column category cards (icon/name/count/arrow) → browse CTA.
- **Mobile/tablet layout:** Compact hero and search → wrapping or scrollable chips → readable category rows; counts align without truncation.
- **Release guard:** Categories navigate real taxonomy; no sample counts or invented categories.
- **Evidence required:** actual route/template, permission scope, fixture/state, desktop and mobile screenshots, action/negative tests and any deviations in ledger. Status: unverified.
- **Audit action:** Compare the actual permitted routes and named panels; execute the release guard with safe fixtures and capture both successful and denied/error outcomes where applicable. Record real handlers and test evidence.
- **Initial audit decision:** `NOT_CHECKED` — no current screenshot, source or test evidence attached to this row.

### U05 — Community suggestions

- **Archive path / board size:** `Userweb/DocoDive Community Suggestions UI.png` · 1672 × 941
- **Constituent panels:** Desktop and mobile suggestion list with expanded conversation
- **Source obligations:** Summary metrics, search, All ideas/Team replied/Most supported/Recent filters, sort, expandable suggestion cards, support counts and threaded Official replies. Includes deleted-user presentation.
- **Desktop layout:** Heading and compose action, compact metrics, search/filter/sort, full-width idea cards; expanded discussion beneath selected card, replies threaded, official identity near names.
- **Mobile/tablet layout:** Metrics compact, compose near heading, filter sheet/chips, stacked cards and expanded thread with limited indent.
- **Release guard:** Retain reply drafts and retry, deleted-user display, authentic support counts, no internal notes on public UI.
- **Evidence required:** actual route/template, permission scope, fixture/state, desktop and mobile screenshots, action/negative tests and any deviations in ledger. Status: unverified.
- **Audit action:** Compare the actual permitted routes and named panels; execute the release guard with safe fixtures and capture both successful and denied/error outcomes where applicable. Record real handlers and test evidence.
- **Initial audit decision:** `NOT_CHECKED` — no current screenshot, source or test evidence attached to this row.

### U06 — Community leaderboard, contributions, badges and guidelines

- **Archive path / board size:** `Userweb/DocoDive Community UI Showcase.png` · 1536 × 1024
- **Constituent panels:** Four desktop pages and four corresponding mobile views
- **Source obligations:** Leaderboard podium and rankings. Contributions summary, statuses and activity tabs. Earned/locked/progress badges. Guidelines section navigation and mobile accordions. Preserve actual contribution and badge rules.
- **Desktop layout:** Leaderboard: podium then ranking table. Contributions: summary and filtered activity. Badges: earned/locked grid with progress. Guidelines: section navigation + readable article.
- **Mobile/tablet layout:** Compact podium/list, activity cards, badge grid and mobile accordions for guidelines. Keep full content available and keyboard accessible.
- **Release guard:** Actual ranking rules/tie behavior, visibility, contribution status and badge eligibility; do not infer progress or claims.
- **Evidence required:** actual route/template, permission scope, fixture/state, desktop and mobile screenshots, action/negative tests and any deviations in ledger. Status: unverified.
- **Audit action:** Compare the actual permitted routes and named panels; execute the release guard with safe fixtures and capture both successful and denied/error outcomes where applicable. Record real handlers and test evidence.
- **Initial audit decision:** `NOT_CHECKED` — no current screenshot, source or test evidence attached to this row.

### U07 — Search results

- **Archive path / board size:** `Userweb/DocoDive HTML Search Experience Mockup.png` · 1672 × 941
- **Constituent panels:** Desktop global search results and mobile search
- **Source obligations:** Visible query with clear/submit, All/Books/Learning Hubs/Community tabs, mixed result rows, recent searches, trending topics, filters and sorting. Results follow search controls. Search domains depend on existing supported sources.
- **Desktop layout:** Search heading/input and visible query → domain tabs → filters/sort → mixed results with type and snippets; optional recent/trending rail.
- **Mobile/tablet layout:** Full-width search controls; scope tabs scroll or wrap; filters sheet; results below, recent/trending only when useful.
- **Release guard:** Keep URL/query and keyboard support, no private content leakage, honest unsupported search domain and no-results state.
- **Evidence required:** actual route/template, permission scope, fixture/state, desktop and mobile screenshots, action/negative tests and any deviations in ledger. Status: unverified.
- **Audit action:** Compare the actual permitted routes and named panels; execute the release guard with safe fixtures and capture both successful and denied/error outcomes where applicable. Record real handlers and test evidence.
- **Initial audit decision:** `NOT_CHECKED` — no current screenshot, source or test evidence attached to this row.

### U08 — Public homepage

- **Archive path / board size:** `Userweb/DocoDive Learning Library Homepage.png` · 1024 × 1536
- **Constituent panels:** Full desktop landing-page composition
- **Source obligations:** Navbar, split illustrated hero, search/topic chips/upload action, three-benefit strip, Book of the Day, categories, recommendations, new arrivals, why-learn section, library covers, community voice, newsletter and multi-column footer. Preserve section order and functioning destinations.
- **Desktop layout:** Apply §6 baseline composition until order change approved. Preserve upload action if authorized, recommendations, all books, learning/community entries and footer.
- **Mobile/tablet layout:** U12 determines mobile sections and drawer; reduce decorative art and keep search first.
- **Release guard:** Use genuine records and valid routes; compare against current approved ordering, do not adopt new future banner prematurely.
- **Evidence required:** actual route/template, permission scope, fixture/state, desktop and mobile screenshots, action/negative tests and any deviations in ledger. Status: unverified.
- **Audit action:** Compare the actual permitted routes and named panels; execute the release guard with safe fixtures and capture both successful and denied/error outcomes where applicable. Record real handlers and test evidence.
- **Initial audit decision:** `NOT_CHECKED` — no current screenshot, source or test evidence attached to this row.

### U09 — My Library statistics, achievements and badge settings

- **Archive path / board size:** `Userweb/DocoDive Library Badges Dashboard.png` · 1192 × 1320
- **Constituent panels:** Desktop stats and badge-settings page, mobile stats and mobile badge list/settings entry
- **Source obligations:** Profile sidebar, achievement banner, four metrics, activity mix, next actions, badge grid with state filters, visibility/progress/notification toggles. Badge counts contradict some drawn cards and must come from application data.
- **Desktop layout:** Personal library sidebar + achievement banner, summary KPI strip, activity distribution, next actions; dedicated badge settings with grid and toggles.
- **Mobile/tablet layout:** Stat cards 1–2 columns, progress and badge grid below, settings link followed by actual preferences.
- **Release guard:** All stats and earned/locked values from actual existing rules; privacy/notification switches persist only if implemented.
- **Evidence required:** actual route/template, permission scope, fixture/state, desktop and mobile screenshots, action/negative tests and any deviations in ledger. Status: unverified.
- **Audit action:** Compare the actual permitted routes and named panels; execute the release guard with safe fixtures and capture both successful and denied/error outcomes where applicable. Record real handlers and test evidence.
- **Initial audit decision:** `NOT_CHECKED` — no current screenshot, source or test evidence attached to this row.

### U10 — Personal library page family

- **Archive path / board size:** `Userweb/DocoDive Library Dashboard Showcase.png` · 1536 × 1024
- **Constituent panels:** Desktop stats overview, mobile stats/achievements/favorites/settings, six lower page examples
- **Source obligations:** Lower examples cover Favorites, Downloads, My Reviews, Reading List, Achievements and Library Settings. Includes search/view modes, review edit/delete, reading-state tabs and download progress. Connect My Books and every existing sidebar destination.
- **Desktop layout:** Shared My Library rail, content header and filters; dedicated favorites/downloads/reviews/reading list/achievements/settings views, not a new separate account system.
- **Mobile/tablet layout:** Compact My Library nav or menu; record cards for book lists, review actions and progress with meaningful states.
- **Release guard:** Every existing sidebar destination reachable; distinguish download-link click vs completed download; preserve review actions and history.
- **Evidence required:** actual route/template, permission scope, fixture/state, desktop and mobile screenshots, action/negative tests and any deviations in ledger. Status: unverified.
- **Audit action:** Compare the actual permitted routes and named panels; execute the release guard with safe fixtures and capture both successful and denied/error outcomes where applicable. Record real handlers and test evidence.
- **Initial audit decision:** `NOT_CHECKED` — no current screenshot, source or test evidence attached to this row.

### U11 — Explore the Library catalog

- **Archive path / board size:** `Userweb/DocoDive Library Desktop and Mobile UI.png` · 1536 × 1024
- **Constituent panels:** Desktop filter-sidebar/grid catalog and mobile list catalog
- **Source obligations:** Hero metrics, search, category chips, grid/list controls, category/language/format/price/rating filters, apply/reset, sort and pagination. Covers, bookmark, preview/details and real activity metadata. Supported formats and pricing derive from the product.
- **Desktop layout:** Catalog header, search and top-level chips; left filter rail; right toolbar count/sort/grid-list, card/list results, pagination.
- **Mobile/tablet layout:** Search → filter and sort controls → results; filter drawer with apply/reset; card/list layouts based on actual width.
- **Release guard:** Preserve query contracts, existing search/filter options, pagination; no paid filters/new formats by mockup.
- **Evidence required:** actual route/template, permission scope, fixture/state, desktop and mobile screenshots, action/negative tests and any deviations in ledger. Status: unverified.
- **Audit action:** Compare the actual permitted routes and named panels; execute the release guard with safe fixtures and capture both successful and denied/error outcomes where applicable. Record real handlers and test evidence.
- **Initial audit decision:** `NOT_CHECKED` — no current screenshot, source or test evidence attached to this row.

### U12 — Homepage mobile behavior and drawer

- **Archive path / board size:** `Userweb/DocoDive Mobile Responsive Design Showcase.png` · 1024 × 1536
- **Constituent panels:** Long mobile homepage plus nine detail panels
- **Source obligations:** Detail panels show hero, categories, recommendations, arrivals, why-learn, library covers, community voice, newsletter and mobile menu drawer. Mobile examples mix compact multi-card rows and single-card carousels. Select by measured usable width and maintain accessible controls.
- **Desktop layout:** U08 counterpart; no independent desktop design. Compare app interior, not device-frame presentation annotations.
- **Mobile/tablet layout:** Header/drawer → hero → category tiles → recommendation/arrival sections → benefits/full library → community/newsletter/footer. Carousels only with accessible navigation.
- **Release guard:** Prevent overflow and clipped cards; all desktop destinations remain reachable; no fake phone bezel/status bar.
- **Evidence required:** actual route/template, permission scope, fixture/state, desktop and mobile screenshots, action/negative tests and any deviations in ledger. Status: unverified.
- **Audit action:** Compare the actual permitted routes and named panels; execute the release guard with safe fixtures and capture both successful and denied/error outcomes where applicable. Record real handlers and test evidence.
- **Initial audit decision:** `NOT_CHECKED` — no current screenshot, source or test evidence attached to this row.

### U13 — New books catalog

- **Archive path / board size:** `Userweb/DocoDive New Books Catalog UI.png` · 1536 × 1024
- **Constituent panels:** Desktop new-arrivals grid and mobile list
- **Source obligations:** New-arrivals hero, search, filters, grid/list toggle, newest sort, result count, category tabs, New badges, bookmark/preview/details actions and pagination.
- **Desktop layout:** New-arrivals heading/hero, compact stats only if real, search/tabs/filter/sort, grid/list and result count, pagination.
- **Mobile/tablet layout:** Same catalog control sequence, responsive cards/list; New badge only if definition supported.
- **Release guard:** Actual date ordering, filter parity and real count; no duplicate catalog implementation.
- **Evidence required:** actual route/template, permission scope, fixture/state, desktop and mobile screenshots, action/negative tests and any deviations in ledger. Status: unverified.
- **Audit action:** Compare the actual permitted routes and named panels; execute the release guard with safe fixtures and capture both successful and denied/error outcomes where applicable. Record real handlers and test evidence.
- **Initial audit decision:** `NOT_CHECKED` — no current screenshot, source or test evidence attached to this row.

### U14 — Notifications, detail and notification preferences

- **Archive path / board size:** `Userweb/DocoDive Notification-Settings UI Showcase.png` · 1536 × 1024
- **Constituent panels:** Two desktop panels and four mobile panels
- **Source obligations:** Desktop notifications and settings. Mobile list, notification detail, channels and preferences. In-app/email/browser options, topic toggles, frequency, save/reset and mark-read actions must reflect available delivery integrations.
- **Desktop layout:** Notifications list with type filters; separate preference view with channels, topics and frequency; save/reset in logical form footer.
- **Mobile/tablet layout:** List → detail as separate view/sheet; channels and preference controls single column.
- **Release guard:** Only supported delivery channels; preferences server confirmed and honored; no fake browser push.
- **Evidence required:** actual route/template, permission scope, fixture/state, desktop and mobile screenshots, action/negative tests and any deviations in ledger. Status: unverified.
- **Audit action:** Compare the actual permitted routes and named panels; execute the release guard with safe fixtures and capture both successful and denied/error outcomes where applicable. Record real handlers and test evidence.
- **Initial audit decision:** `NOT_CHECKED` — no current screenshot, source or test evidence attached to this row.

### U15 — Notification center and bell popover

- **Archive path / board size:** `Userweb/DocoDive Notifications Dashboard Mockup.png` · 1536 × 1024
- **Constituent panels:** Desktop full page and compact popover, mobile full page and overlay popover
- **Source obligations:** Type navigation, unread indicators, state-colored rows, contextual destinations, unread count, mark-all-read, pagination and View All action. Complements U14 with actual bell interaction.
- **Desktop layout:** Full-page inbox type navigation and list; bell opens compact anchored popover with unread count, items and View all.
- **Mobile/tablet layout:** Fit popover within viewport or use accessible overlay; full page rows wrap with timestamp/status.
- **Release guard:** Mark-read and mark-all-read behavior, real unread counts and authenticated destinations, keyboard dismissal.
- **Evidence required:** actual route/template, permission scope, fixture/state, desktop and mobile screenshots, action/negative tests and any deviations in ledger. Status: unverified.
- **Audit action:** Compare the actual permitted routes and named panels; execute the release guard with safe fixtures and capture both successful and denied/error outcomes where applicable. Record real handlers and test evidence.
- **Initial audit decision:** `NOT_CHECKED` — no current screenshot, source or test evidence attached to this row.

### U16 — Profile and edit profile

- **Archive path / board size:** `Userweb/DocoDive Profile Redesign Showcase.png` · 1672 × 941
- **Constituent panels:** Desktop profile/edit and mobile profile/edit
- **Source obligations:** Landscape cover, overlapping avatar, identity verification, stats, about-reader and achievements. Edit fields, bio count, photo, links/socials, interests and save/cancel. Keep public/private fields and current badge resolver correct.
- **Desktop layout:** Profile banner + overlapping circular avatar; identity/bio, meaningful stats, achievements; edit page main fields and side photo/public-preview panel.
- **Mobile/tablet layout:** Cover/avatar, name and identity then summary cards and achievements; edit form single column/photo early.
- **Release guard:** Correct public/private visibility, safe links and avatar validation, actual verified badge resolver, save persists.
- **Evidence required:** actual route/template, permission scope, fixture/state, desktop and mobile screenshots, action/negative tests and any deviations in ledger. Status: unverified.
- **Audit action:** Compare the actual permitted routes and named panels; execute the release guard with safe fixtures and capture both successful and denied/error outcomes where applicable. Record real handlers and test evidence.
- **Initial audit decision:** `NOT_CHECKED` — no current screenshot, source or test evidence attached to this row.

### U17 — Book quick preview and full details

- **Archive path / board size:** `Userweb/DocoDive Python Book Experience.png` · 1536 × 1024
- **Constituent panels:** Desktop quick-preview overlay, full detail/About, Reviews and Related Books panels
- **Source obligations:** Cover/metadata, QR/share/library actions, read/details/download controls, metadata strip and tabbed content. Reuse existing preview API and PDF reader. Sample author, ratings, license and publication metadata require real values.
- **Desktop layout:** Quick preview dialog: cover + metadata/actions and tabs; full detail: breadcrumb, book hero, about/reviews/related sections, QR/share where supported.
- **Mobile/tablet layout:** Cover and title then usable action group; metadata below and tabs; U03 for review composition.
- **Release guard:** Keep preview open/reader handoff as current contract, errors and PDF availability, real book rights and review metadata.
- **Evidence required:** actual route/template, permission scope, fixture/state, desktop and mobile screenshots, action/negative tests and any deviations in ledger. Status: unverified.
- **Audit action:** Compare the actual permitted routes and named panels; execute the release guard with safe fixtures and capture both successful and denied/error outcomes where applicable. Record real handlers and test evidence.
- **Initial audit decision:** `NOT_CHECKED` — no current screenshot, source or test evidence attached to this row.

### U18 — Python category/books

- **Archive path / board size:** `Userweb/DocoDive Python Books Redesign Showcase.png` · 1672 × 941
- **Constituent panels:** Desktop Python catalog and mobile counterpart
- **Source obligations:** Python hero/counts, horizontal topic navigation, four learning-path cards, filters, sort/view controls, book grid/list and pagination. Beginner/Intermediate/Advanced/Practice destinations connect to U19 and U20.
- **Desktop layout:** Subject hero and real counts, topic navigation, four level/practice entry cards; catalog controls and book grid/pagination.
- **Mobile/tablet layout:** Compact subject header, horizontally scrollable accessible tabs/stacked pathways, then results.
- **Release guard:** Actual course/level/practice links, no fabricated totals or separate duplicate taxonomy.
- **Evidence required:** actual route/template, permission scope, fixture/state, desktop and mobile screenshots, action/negative tests and any deviations in ledger. Status: unverified.
- **Audit action:** Compare the actual permitted routes and named panels; execute the release guard with safe fixtures and capture both successful and denied/error outcomes where applicable. Record real handlers and test evidence.
- **Initial audit decision:** `NOT_CHECKED` — no current screenshot, source or test evidence attached to this row.

### U19 — Python lessons and practice resources

- **Archive path / board size:** `Userweb/DocoDive Python Learning Experience Mockup.png` · 1536 × 1024
- **Constituent panels:** Desktop beginner lesson plus practice configuration, with mobile counterparts
- **Source obligations:** Lesson uses course outline, central objectives/content/code/practice and progress/resources rail. Practice uses stats, level/topic/mode/difficulty controls and topic list. Preserve authored lesson content, hints, solutions and persisted progress.
- **Desktop layout:** Protected course outline left, lesson content center, progress/resource rail if enough room. Separate practice form with stats and level/topic/mode/difficulty controls, topic list below.
- **Mobile/tablet layout:** Outline drawer/accordion; lesson first; practice configuration stacked with feedback, not hidden below graphs.
- **Release guard:** Reuse actual authored content, hints, solutions and progress; preserve current practice routes and browser state.
- **Evidence required:** actual route/template, permission scope, fixture/state, desktop and mobile screenshots, action/negative tests and any deviations in ledger. Status: unverified.
- **Audit action:** Compare the actual permitted routes and named panels; execute the release guard with safe fixtures and capture both successful and denied/error outcomes where applicable. Record real handlers and test evidence.
- **Initial audit decision:** `NOT_CHECKED` — no current screenshot, source or test evidence attached to this row.

### U20 — Python lesson shell

- **Archive path / board size:** `Userweb/DocoDive Python Learning Hub Mockup.png` · 1536 × 1024
- **Constituent panels:** Desktop three-column lesson and mobile lesson
- **Source obligations:** Expanded course navigation, active lesson, objectives, introduction, copyable code, hint/solution/run area, previous/next, progress ring and resources. Overlaps U19 and shows different example lesson totals. Use repository curriculum and progress keys.
- **Desktop layout:** Primary detailed edX-style lesson: outline, current lesson header/objectives/introduction, code, Try it yourself, hint/solution, previous/next; optional progress/resources rail.
- **Mobile/tablet layout:** Expandable course outline, lesson content in reading order, code bounded to internal scrolling, navigation at bottom.
- **Release guard:** Protected layout and current curriculum; run button only if execution capability is safe and supported.
- **Evidence required:** actual route/template, permission scope, fixture/state, desktop and mobile screenshots, action/negative tests and any deviations in ledger. Status: unverified.
- **Audit action:** Compare the actual permitted routes and named panels; execute the release guard with safe fixtures and capture both successful and denied/error outcomes where applicable. Record real handlers and test evidence.
- **Initial audit decision:** `NOT_CHECKED` — no current screenshot, source or test evidence attached to this row.

### U21 — Recommendations hub

- **Archive path / board size:** `Userweb/DocoDive Recommendation Hub UI Mockup.png` · 1536 × 1024
- **Constituent panels:** Desktop recommendations with right rail and mobile counterpart
- **Source obligations:** Category tabs, course cards with continue/start/progress, book cards with library actions, learning path, trending, practice/projects/resources and preferences CTA. Use existing recommendation sources and supported content types.
- **Desktop layout:** Recommendations tabs → course cards and book cards grouped; right rail with paths/trending/practice/resources/preferences; Continue only for real progress.
- **Mobile/tablet layout:** Main relevant content first; contextual rail follows main sections; filter tabs wrap.
- **Release guard:** Actual recommendation sources, supported resource types and preferences; no personalization claim without backing data.
- **Evidence required:** actual route/template, permission scope, fixture/state, desktop and mobile screenshots, action/negative tests and any deviations in ledger. Status: unverified.
- **Audit action:** Compare the actual permitted routes and named panels; execute the release guard with safe fixtures and capture both successful and denied/error outcomes where applicable. Record real handlers and test evidence.
- **Initial audit decision:** `NOT_CHECKED` — no current screenshot, source or test evidence attached to this row.

### A01 — Admin Studio sign-in and verification

- **Archive path / board size:** `Admin/DocoDive Admin Authentication Redesign.png` · 1448 × 1086
- **Constituent panels:** Desktop login and verification, plus two mobile counterparts
- **Source obligations:** Blue/teal/lavender split auth cards, explanatory illustration, email/password, visibility toggle, six-digit code, resend feedback and navigation. Screenshot states five-minute codes, three attempts, 60-second resend and five sends/hour. Verify actual configured limits.
- **Desktop layout:** Standalone Studio auth shell: brand, sign-in or verification form first; complementary illustration/instructions to side.
- **Mobile/tablet layout:** Single-column form with accessible one-time code entry, clear resend/timing and back.
- **Release guard:** Never adopt example OTP limits as config; verify server attempt/expiry/cooldown and actual current grants.
- **Evidence required:** actual route/template, permission scope, fixture/state, desktop and mobile screenshots, action/negative tests and any deviations in ledger. Status: unverified.
- **Audit action:** Compare the actual permitted routes and named panels; execute the release guard with safe fixtures and capture both successful and denied/error outcomes where applicable. Record real handlers and test evidence.
- **Initial audit decision:** `NOT_CHECKED` — no current screenshot, source or test evidence attached to this row.

### A02 — Admin Studio overview and shared shell

- **Archive path / board size:** `Admin/DocoDive Admin Studio Dashboard Overview.png` · 1536 × 1024
- **Constituent panels:** Desktop overview and mobile dashboard
- **Source obligations:** Grouped sidebar, breadcrumb/search/theme/notifications/account toolbar, gradient hero with account metadata, four metrics, activity chart, publication ring, quick actions, queues, recent books and mobile bottom navigation.
- **Desktop layout:** Role-scoped sidebar/topbar → page header/quick action → four concise KPI tiles → activity chart + status/distribution → task queues/recent books.
- **Mobile/tablet layout:** Compact KPI summary, immediate quick actions and queue links, responsive chart; lower secondary insight.
- **Release guard:** All metrics scoped and labeled; workspace links reflect real role; no fake business numbers.
- **Evidence required:** actual route/template, permission scope, fixture/state, desktop and mobile screenshots, action/negative tests and any deviations in ledger. Status: unverified.
- **Audit action:** Compare the actual permitted routes and named panels; execute the release guard with safe fixtures and capture both successful and denied/error outcomes where applicable. Record real handlers and test evidence.
- **Initial audit decision:** `NOT_CHECKED` — no current screenshot, source or test evidence attached to this row.

### A03 — Support-team session history and workspace access management

- **Archive path / board size:** `Admin/DocoDive Admin Studio Interface Suite.png` · 1536 × 1024
- **Constituent panels:** Two desktop pages and two mobile counterparts
- **Source obligations:** All Sessions History has session metrics, charts, workspace/member/reason/date filters, table, export and pagination. Manage Access has grant counts, member list, grant/update/revoke and audit entry points. This is a two-page board despite its generic filename.
- **Desktop layout:** Sessions: header, metrics/trend, workspace/member/reason/date filters, table/export. Access: grant counts, member list, grant update/revoke with audit entry.
- **Mobile/tablet layout:** Sessions as accessible records or bounded table, filters drawer; access member details with clearly separate actions.
- **Release guard:** Owner/authorized grant scope and session export validation, revocation on next request, no bearer tokens in table.
- **Evidence required:** actual route/template, permission scope, fixture/state, desktop and mobile screenshots, action/negative tests and any deviations in ledger. Status: unverified.
- **Audit action:** Compare the actual permitted routes and named panels; execute the release guard with safe fixtures and capture both successful and denied/error outcomes where applicable. Record real handlers and test evidence.
- **Initial audit decision:** `NOT_CHECKED` — no current screenshot, source or test evidence attached to this row.

### A04 — Admin book upload workflow

- **Archive path / board size:** `Admin/DocoDive Admin Studio Upload Workflow.png` · 1536 × 1024
- **Constituent panels:** Desktop upload/review form, mobile upload step and mobile review step
- **Source obligations:** Upload/extract, review and publish stepper. Dropzone, file/progress row, editable metadata and cover, analysis/guidance rail, cancel/draft/review actions. Sample 500 MB PDF and 10 MB cover limits and AI labels require source validation.
- **Desktop layout:** Task-first header → stepper → visible dropzone/file row, metadata/cover editor, analysis/guidance rail; primary review/publish control based on state. Charts secondary.
- **Mobile/tablet layout:** File select accessible immediately; step-by-step form, metadata and preview stack; explicit upload/processing/validation states.
- **Release guard:** Validate actual file limits, no fake AI result, preserve partial-failure/retry, approval and publication authority.
- **Evidence required:** actual route/template, permission scope, fixture/state, desktop and mobile screenshots, action/negative tests and any deviations in ledger. Status: unverified.
- **Audit action:** Compare the actual permitted routes and named panels; execute the release guard with safe fixtures and capture both successful and denied/error outcomes where applicable. Record real handlers and test evidence.
- **Initial audit decision:** `NOT_CHECKED` — no current screenshot, source or test evidence attached to this row.

### A05 — Admin users and member activity

- **Archive path / board size:** `Admin/DocoDive Admin Studio User Management Dashboard.png` · 1536 × 1024
- **Constituent panels:** Desktop user directory and member activity, four mobile directory/activity views
- **Source obligations:** Directory metrics, status tabs, search/filters, import/add/export controls and pagination. Member profile/role entry, activity tabs, charts, daily activity and private account details. Preserve permissions and existing identity rules.
- **Desktop layout:** User directory title/actions → compact metrics → tabs/search/filter → table and pagination. Member detail header, profile/status, activity tabs and authorized private details; supporting chart.
- **Mobile/tablet layout:** Directory cards and filter sheet; member detail separate view with activity and allowed edit actions.
- **Release guard:** No unsupported import/bulk add, private data limited to authorized scope, permission changes audited.
- **Evidence required:** actual route/template, permission scope, fixture/state, desktop and mobile screenshots, action/negative tests and any deviations in ledger. Status: unverified.
- **Audit action:** Compare the actual permitted routes and named panels; execute the release guard with safe fixtures and capture both successful and denied/error outcomes where applicable. Record real handlers and test evidence.
- **Initial audit decision:** `NOT_CHECKED` — no current screenshot, source or test evidence attached to this row.

### A06 — Book approvals and submission review

- **Archive path / board size:** `Admin/DocoDive Book Approvals Dashboard.png` · 1536 × 1024
- **Constituent panels:** Desktop approval dashboard, mobile list and mobile submission review
- **Source obligations:** Metrics, approval activity and status distribution, All/Pending/Approved/Rejected tabs, filters/table and review action. Detail includes file/page metadata, expandable book/cover/analysis sections, approve and reject.
- **Desktop layout:** Pending review task visible early; compact stats; status tabs/filter/table or cards; selected submission detail/preview metadata with actions; trends secondary.
- **Mobile/tablet layout:** Queue list → item review, readable file metadata, expandable sections, permitted approve/reject action near task.
- **Release guard:** Accurate states, prevent concurrent double decision, preserve R2/content and audit outcomes; no fake success.
- **Evidence required:** actual route/template, permission scope, fixture/state, desktop and mobile screenshots, action/negative tests and any deviations in ledger. Status: unverified.
- **Audit action:** Compare the actual permitted routes and named panels; execute the release guard with safe fixtures and capture both successful and denied/error outcomes where applicable. Record real handlers and test evidence.
- **Initial audit decision:** `NOT_CHECKED` — no current screenshot, source or test evidence attached to this row.

### A07 — Admin books across publication states

- **Archive path / board size:** `Admin/DocoDive Books Management Showcase.png` · 1448 × 1086
- **Constituent panels:** Desktop All Books, Approved, Pending Review and Rejected. Mobile All Books and Pending Review
- **Source obligations:** Catalog table, filters, stats, insights and recent uploads. Pending actions include approve/request changes/reject. Rejected shows reasons, notes and reopen/delete examples. Counts and allowed transitions come from existing workflow.
- **Desktop layout:** Books catalogue header/upload, status tabs, search/filter/sort, actionable table; insights lower/side. All/Approved/Pending/Rejected use same shell.
- **Mobile/tablet layout:** Status controls before card rows or bounded table; detail or menu for actions.
- **Release guard:** Preserve edit/read/delete/reopen only if existing state permits. Real status and reason; no destructive default.
- **Evidence required:** actual route/template, permission scope, fixture/state, desktop and mobile screenshots, action/negative tests and any deviations in ledger. Status: unverified.
- **Audit action:** Compare the actual permitted routes and named panels; execute the release guard with safe fixtures and capture both successful and denied/error outcomes where applicable. Record real handlers and test evidence.
- **Initial audit decision:** `NOT_CHECKED` — no current screenshot, source or test evidence attached to this row.

### A08 — Help-content revision approvals

- **Archive path / board size:** `Admin/DocoDive Content Approval States Showcase.png` · 1672 × 941
- **Constituent panels:** Five desktop states and five corresponding mobile states, plus workflow annotations
- **Source obligations:** Pending Review with selected revision detail, Approved, Published Versions, Changes Requested and Rejected. Preserve review/revision/version history, reason feedback, audit links and separate approval/publication permissions.
- **Desktop layout:** Help content review queue early; status tabs Pending/Approved/Published Versions/Changes Requested/Rejected; split list and revision detail/time line; approve/publish separate.
- **Mobile/tablet layout:** Queue → selected revision and history → authorized actions, back to same filter.
- **Release guard:** Distinguish draft/revision/version, no support self-approval unless explicitly permitted; real decision history.
- **Evidence required:** actual route/template, permission scope, fixture/state, desktop and mobile screenshots, action/negative tests and any deviations in ledger. Status: unverified.
- **Audit action:** Compare the actual permitted routes and named panels; execute the release guard with safe fixtures and capture both successful and denied/error outcomes where applicable. Record real handlers and test evidence.
- **Initial audit decision:** `NOT_CHECKED` — no current screenshot, source or test evidence attached to this row.

### A09 — Escalated issues populated list and detail

- **Archive path / board size:** `Admin/DocoDive Escalated Issues Dashboard Mockup.png` · 1536 × 1024
- **Constituent panels:** Desktop issue dashboard with selected detail, mobile list and detail
- **Source obligations:** Gradient hero, four status metrics, activity/type charts, filters/table, priority labels and selected issue actions. Resolve/assign/reject and new-escalation/export examples must use established permissions.
- **Desktop layout:** Issue heading/create if valid, compact status metrics; filters/list with selected detail panel, priority and workflow actions; trend/type charts secondary.
- **Mobile/tablet layout:** Status tabs and filtered issue cards first, selected detail with timeline/actions.
- **Release guard:** Existing assign/resolve/reject/escalate transitions only, audit and user scope correct.
- **Evidence required:** actual route/template, permission scope, fixture/state, desktop and mobile screenshots, action/negative tests and any deviations in ledger. Status: unverified.
- **Audit action:** Compare the actual permitted routes and named panels; execute the release guard with safe fixtures and capture both successful and denied/error outcomes where applicable. Record real handlers and test evidence.
- **Initial audit decision:** `NOT_CHECKED` — no current screenshot, source or test evidence attached to this row.

### A10 — Escalated issue status and empty states

- **Archive path / board size:** `Admin/DocoDive Escalated Issues Dashboard Showcase.png` · 1536 × 1024
- **Constituent panels:** Four desktop states and four mobile counterparts
- **Source obligations:** Open, In Progress and Escalated empty queues. Resolved contains one removal request, timeline and summary. Explicit empty-chart treatment. Complements A09 with sparse real-world states.
- **Desktop layout:** Reuse A09 shell for Open/In Progress/Escalated/Resolved. Zero queues get purposeful empty state; selected resolved record shows timeline.
- **Mobile/tablet layout:** Same tabs and empty states; resolved detail separate view.
- **Release guard:** Never render invented issue or chart points; zero and unavailable separate; no wrong status actions.
- **Evidence required:** actual route/template, permission scope, fixture/state, desktop and mobile screenshots, action/negative tests and any deviations in ledger. Status: unverified.
- **Audit action:** Compare the actual permitted routes and named panels; execute the release guard with safe fixtures and capture both successful and denied/error outcomes where applicable. Record real handlers and test evidence.
- **Initial audit decision:** `NOT_CHECKED` — no current screenshot, source or test evidence attached to this row.

### A11 — Moderation audit and removal detail

- **Archive path / board size:** `Admin/DocoDive Moderation Audit Dashboard Showcase.png` · 1672 × 941
- **Constituent panels:** Desktop audit dashboard, mobile overview and mobile removal detail
- **Source obligations:** Audit metrics/chart, community-record type/ID lookup, recent removals, decision timeline, record details, staff reference and email delivery status. My Official Replies link. Never expose secret bearer tokens through displayed audit identifiers.
- **Desktop layout:** Audit header/lookup (type/ID), compact metrics, record list; selected record detail, actor and decision timeline, delivery state.
- **Mobile/tablet layout:** Lookup followed by audit cards, separate detail view; long identifiers wrap.
- **Release guard:** No secret tokens; read-only audit except allowed workflow entries; export scope and official actor attribution.
- **Evidence required:** actual route/template, permission scope, fixture/state, desktop and mobile screenshots, action/negative tests and any deviations in ledger. Status: unverified.
- **Audit action:** Compare the actual permitted routes and named panels; execute the release guard with safe fixtures and capture both successful and denied/error outcomes where applicable. Record real handlers and test evidence.
- **Initial audit decision:** `NOT_CHECKED` — no current screenshot, source or test evidence attached to this row.

### A12 — Official account identity and ownership

- **Archive path / board size:** `Admin/DocoDive Official Account Dashboard.png` · 1536 × 1024
- **Constituent panels:** Desktop official account, mobile overview and mobile edit profile
- **Source obligations:** Representative identity, public profile/edit actions, books/comments/points, activity and owner-only transfer with repeated username confirmation. Keep ownership transfer, grants and current identity resolver semantics.
- **Desktop layout:** Official identity/profile card, real activity/stats and edit link; owner transfer in isolated clearly labeled high-risk section.
- **Mobile/tablet layout:** Identity summary, allowed edit action, then stats and transfer section only for authorized owner.
- **Release guard:** Repeated confirmation and server authorization for ownership transfer, preserve current badge/grant rules.
- **Evidence required:** actual route/template, permission scope, fixture/state, desktop and mobile screenshots, action/negative tests and any deviations in ledger. Status: unverified.
- **Audit action:** Compare the actual permitted routes and named panels; execute the release guard with safe fixtures and capture both successful and denied/error outcomes where applicable. Record real handlers and test evidence.
- **Initial audit decision:** `NOT_CHECKED` — no current screenshot, source or test evidence attached to this row.

### A13 — Pending account deletions

- **Archive path / board size:** `Admin/DocoDive Pending Deletions Dashboard.png` · 1536 × 1024
- **Constituent panels:** Desktop dashboard, mobile overview/request detail and six lower lifecycle panels
- **Source obligations:** Pending Requests, Awaiting Approval, Scheduled Queue, Restored, Cancelled and Retention Archive. Request/reason/UTC eligibility columns and approve/cancel/reject controls. Sample 15-day grace and retention examples require current policy validation.
- **Desktop layout:** Deletion queues/status tabs and urgent timing early; compact stats, filters/table; selected request detail with allowed actions and retention info.
- **Mobile/tablet layout:** Lifecycle tabs → request cards → separate detail showing exact eligibility/time/reason; dangerous actions separated.
- **Release guard:** Actual policy times, UTC and localized display as appropriate; approve/cancel/reject/restore only from valid state.
- **Evidence required:** actual route/template, permission scope, fixture/state, desktop and mobile screenshots, action/negative tests and any deviations in ledger. Status: unverified.
- **Audit action:** Compare the actual permitted routes and named panels; execute the release guard with safe fixtures and capture both successful and denied/error outcomes where applicable. Record real handlers and test evidence.
- **Initial audit decision:** `NOT_CHECKED` — no current screenshot, source or test evidence attached to this row.

### A14 — Support team management and invitation

- **Archive path / board size:** `Admin/DocoDive Support Team Dashboard.png` · 1536 × 1024
- **Constituent panels:** Desktop team dashboard, mobile overview and mobile invite
- **Source obligations:** Teammates/invitations/sessions/grants, sign-in chart, access breakdown, team list, invite form, recent sessions, access audit and activity trends. Sample 48-hour invitation rule requires validation. Session history/manage access link to A03.
- **Desktop layout:** Team/permissions header with authorized invite action early; compact counts, member/invite list, access summary and session/audit links; charts lower.
- **Mobile/tablet layout:** Invite action prominent; compact member cards, invite form single column, session history dedicated view.
- **Release guard:** Owner-only actions as defined by source; verify actual invitation TTL, grants, expiry and revocation.
- **Evidence required:** actual route/template, permission scope, fixture/state, desktop and mobile screenshots, action/negative tests and any deviations in ledger. Status: unverified.
- **Audit action:** Compare the actual permitted routes and named panels; execute the release guard with safe fixtures and capture both successful and denied/error outcomes where applicable. Record real handlers and test evidence.
- **Initial audit decision:** `NOT_CHECKED` — no current screenshot, source or test evidence attached to this row.

### A15 — Admin user tracking

- **Archive path / board size:** `Admin/DocoDive User Tracking Dashboard.png` · 1536 × 1024
- **Constituent panels:** Desktop tracking dashboard, mobile overview and mobile recent activity
- **Source obligations:** Page responses, reading opens, download links and active members, activity/type charts, recent/by-member/reading/download/engagement tabs, filters, member rows and export. Preserve event definitions and measured scope.
- **Desktop layout:** Tracking overview with real metric scopes and period, charts as main content, then event-type tabs/filter/table/export.
- **Mobile/tablet layout:** Compact metrics and charts with exact data alternative; recent activity timeline or cards.
- **Release guard:** Define page response, reading open, download-link and active time separately; minimize private activity exposure.
- **Evidence required:** actual route/template, permission scope, fixture/state, desktop and mobile screenshots, action/negative tests and any deviations in ledger. Status: unverified.
- **Audit action:** Compare the actual permitted routes and named panels; execute the release guard with safe fixtures and capture both successful and denied/error outcomes where applicable. Record real handlers and test evidence.
- **Initial audit decision:** `NOT_CHECKED` — no current screenshot, source or test evidence attached to this row.

### S01 — Official Support community inbox

- **Archive path / board size:** `Support Team/DocoDive Community Inbox Redesign.png` · 1672 × 941
- **Constituent panels:** Desktop split conversation workspace, mobile list and mobile conversation detail
- **Source obligations:** Suggestions/Reviews/Questions tabs, search/status/time filters, selected record, reply history, official reply composer, refer-to-Studio and removal-request actions. Internal-note/rich-editor examples require existing data and visibility support.
- **Desktop layout:** Task-first split inbox: filterable list on left, selected conversation on right with identity/type/status/context/history and reply composer. Analytics compact/secondary.
- **Mobile/tablet layout:** List → conversation view/drawer with clear Back preserving filters, reply composer accessible above keyboard.
- **Release guard:** Real support reply actor; refer/removal request only as granted; internal notes not public; preserve drafts and deduplication.
- **Evidence required:** actual route/template, permission scope, fixture/state, desktop and mobile screenshots, action/negative tests and any deviations in ledger. Status: unverified.
- **Audit action:** Compare the actual permitted routes and named panels; execute the release guard with safe fixtures and capture both successful and denied/error outcomes where applicable. Record real handlers and test evidence.
- **Initial audit decision:** `NOT_CHECKED` — no current screenshot, source or test evidence attached to this row.

### S02 — Official Support help content

- **Archive path / board size:** `Support Team/DocoDive Help Content Dashboard Mockup.png` · 1536 × 1024
- **Constituent panels:** Desktop help-content dashboard, mobile overview and mobile create article
- **Source obligations:** Metrics, All/Published/Pending/Drafts/Archived tabs, article filters/list, FAQ/Guide/Article create form, quick actions, performance and categories. Connect editing and submission to A08 revision workflow.
- **Desktop layout:** Help content header/New Draft; tabs and article list, selected editor or form, preview/revision state; compact metrics and insights lower.
- **Mobile/tablet layout:** New Draft accessible immediately; list/cards, full-width title/type/body form and validation.
- **Release guard:** Connect to A08 review lifecycle; no fake WYSIWYG, unauthorized publication or performance data.
- **Evidence required:** actual route/template, permission scope, fixture/state, desktop and mobile screenshots, action/negative tests and any deviations in ledger. Status: unverified.
- **Audit action:** Compare the actual permitted routes and named panels; execute the release guard with safe fixtures and capture both successful and denied/error outcomes where applicable. Record real handlers and test evidence.
- **Initial audit decision:** `NOT_CHECKED` — no current screenshot, source or test evidence attached to this row.

### S03 — My Official Replies

- **Archive path / board size:** `Support Team/DocoDive Official Replies Dashboard.png` · 1536 × 1024
- **Constituent panels:** Desktop replies list and selected detail, mobile list and detail
- **Source obligations:** All/Suggestions/Reviews/Questions filters, reply history and linked original content, metrics, pagination, edit/copy-link and new/export examples. Preserve actual actor attribution and My scope.
- **Desktop layout:** My Official Replies header/filter → list with selected detail showing original context, reply history and permitted edit/link actions.
- **Mobile/tablet layout:** Filtered reply list → detail; clear back and pagination.
- **Release guard:** Preserve My scope and staff attribution. No unrestricted export/other staff access by UI alone.
- **Evidence required:** actual route/template, permission scope, fixture/state, desktop and mobile screenshots, action/negative tests and any deviations in ledger. Status: unverified.
- **Audit action:** Compare the actual permitted routes and named panels; execute the release guard with safe fixtures and capture both successful and denied/error outcomes where applicable. Record real handlers and test evidence.
- **Initial audit decision:** `NOT_CHECKED` — no current screenshot, source or test evidence attached to this row.

### S04 — Official Support sign-in and verification

- **Archive path / board size:** `Support Team/DocoDive Official Support Login Flow.png` · 1536 × 1024
- **Constituent panels:** Desktop teal sign-in, mobile sign-in and mobile verification
- **Source obligations:** Teal/cyan support-specific hero, email/password, remember-me, sign-in code, invitation explanation and back link. OTP entry/resend/countdown. Keep verified-user plus current-grant checks.
- **Desktop layout:** Standalone Support sign-in shell, approved page-specific accent treatment; credentials/verification form with explanation and back link; not Admin screen.
- **Mobile/tablet layout:** Single-column sign-in and code verification; countdown/resend visible, keyboard-safe form.
- **Release guard:** Current grant and verified-account checks on server; no privilege escalation or invented OTP limits.
- **Evidence required:** actual route/template, permission scope, fixture/state, desktop and mobile screenshots, action/negative tests and any deviations in ledger. Status: unverified.
- **Audit action:** Compare the actual permitted routes and named panels; execute the release guard with safe fixtures and capture both successful and denied/error outcomes where applicable. Record real handlers and test evidence.
- **Initial audit decision:** `NOT_CHECKED` — no current screenshot, source or test evidence attached to this row.

### S05 — Official Support reports

- **Archive path / board size:** `Support Team/DocoDive Reports Dashboard Overview.png` · 1199 × 1312
- **Constituent panels:** Desktop full reports page, mobile overview and report detail
- **Source obligations:** Period/workspace/member filters, ticket/help metrics, ticket trends/type donut, community activity, content performance, recent actions, reader activity and insights. Export/schedule examples need capability validation. All values are runtime data.
- **Desktop layout:** Reports header/period filters → concise KPI → ticket trends/type chart and community/help performance → recent actions/details; export if supported.
- **Mobile/tablet layout:** Period filters and summary first, then responsive chart and data views; report detail separate if needed.
- **Release guard:** Use real denominators/filter scope, authorized exports; schedule only if supported, no fixture data in production.
- **Evidence required:** actual route/template, permission scope, fixture/state, desktop and mobile screenshots, action/negative tests and any deviations in ledger. Status: unverified.
- **Audit action:** Compare the actual permitted routes and named panels; execute the release guard with safe fixtures and capture both successful and denied/error outcomes where applicable. Record real handlers and test evidence.
- **Initial audit decision:** `NOT_CHECKED` — no current screenshot, source or test evidence attached to this row.

### S06 — Official Support tickets

- **Archive path / board size:** `Support Team/DocoDive Support Tickets Dashboard.png` · 1536 × 1024
- **Constituent panels:** Desktop tickets dashboard with create form, mobile overview and mobile new ticket
- **Source obligations:** Status metrics, ticket trends/type chart, All/Open/In Progress/Escalated/Resolved tabs, filters/table, title/type/priority/description form and quick actions. Preserve existing detail/conversation and escalation routes.
- **Desktop layout:** Task-first header/Create Ticket → status tabs/filter → ticket list and selected detail/form; compact analytics lower.
- **Mobile/tablet layout:** Create Ticket near top; status filter and ticket cards, separate new-ticket form with fields in order.
- **Release guard:** Preserve existing conversation and escalation policy, valid types/priority, no duplicate ticket on retry.
- **Evidence required:** actual route/template, permission scope, fixture/state, desktop and mobile screenshots, action/negative tests and any deviations in ledger. Status: unverified.
- **Audit action:** Compare the actual permitted routes and named panels; execute the release guard with safe fixtures and capture both successful and denied/error outcomes where applicable. Record real handlers and test evidence.
- **Initial audit decision:** `NOT_CHECKED` — no current screenshot, source or test evidence attached to this row.

### S07 — Official Support overview

- **Archive path / board size:** `Support Team/gofullpage-127-0-0-1-5000-admin-studio-verify-2026-11-16-00_19_52.png` · 1672 × 941
- **Constituent panels:** Desktop Support Overview, mobile overview and mobile Community Inbox
- **Source obligations:** Filename says admin-studio-verify but visible content is Support Overview. Metrics, support activity, issue mix, suggestions/reviews/questions, rankings/book insights and reader activity. Use as the Support dashboard reference, with S01 defining detailed inbox behavior.
- **Desktop layout:** Official Support Overview shell: header/quick actions, concise metrics, support activity/issue mix, inbox/tickets/knowledge tasks and relevant activity.
- **Mobile/tablet layout:** Quick actions and inbox links near header, compressed metrics and charts below; S01 handles inbox detail.
- **Release guard:** This board is Support Overview despite admin-like filename; use authorized scope, no duplicated privileged workspace.
- **Evidence required:** actual route/template, permission scope, fixture/state, desktop and mobile screenshots, action/negative tests and any deviations in ledger. Status: unverified.
- **Audit action:** Compare the actual permitted routes and named panels; execute the release guard with safe fixtures and capture both successful and denied/error outcomes where applicable. Record real handlers and test evidence.
- **Initial audit decision:** `NOT_CHECKED` — no current screenshot, source or test evidence attached to this row.

## 5. Prioritized action plan from historical evidence (revalidate before edits)

| Order | Board(s) | Candidate finding to retest | Fix only if verified | Verification |
|---|---|---|---|---|
| 1 | A04 | Upload obscured by analytics | Place dropzone/stepper and review controls early; move charts below task | Desktop/mobile capture, file invalid/valid/retry, metadata review and server confirmation |
| 2 | A06/A07 | Approval queue and filters too far down | Bring status tabs/first review/actions up; keep concise insights | Authorized approval/rejection, stale submission, queue refresh and denial checks |
| 3 | S01/S03 | Desktop inbox uses narrow column and unused space | Split list/detail with visible reply composer; mobile list to detail | Selection, preserved filters, reply attribution, unauthorized action rejected |
| 4 | S06/S02/A08 | Ticket/draft action crowded out by metrics | Early Create Ticket/New Draft, accessible form, queue and separate revision state | Server-created record, draft submission, scoped review/publish, duplicate submit |
| 5 | A05/A07/A13/A14/A09/A10 | Operational tables/urgent deadlines hidden | Primary controls and meaningful queue status before trends | Filter/pagination, empty state, permissions, deadline/timezone clarity |
| 6 | A02/S07/A15/S05 | Overview visual hierarchy too understated or noisy | Clear KPI tiles, real chart/summary, purposeful quick actions, not fake metrics | Correct scope, data definitions and zero/unavailable states |
| 7 | U08/U12/U11/U17 | Public discovery mismatches or clipping | Preserve approved hero/order, book cards, navigation, read/download paths | Real search, catalog, preview/reader, desktop/mobile & guest handoff |
| 8 | U19/U20 | Python lesson shell restyled or broken | Restore protected outline/content/code/practice composition within existing theme | Existing content, progression and practice controls regression verified |
| 9 | U01/U02/U09/U10/U14/U15/U16/A01/S04 | Account and auth drift | Consistent accessible forms and role-aware session states | Login/recovery/verification/invitation/notification scope and revoked access |
| 10 | All | Shared components/theme/contrast | Minimal token-level correction after dependency analysis | Full shared shell regression across roles and viewport matrix |

Historical details remain in Appendix A. Priorities here are a proposed verification order, not current defect claims. No global redesign, no mandatory redesign of unrelated passing pages, no feature invention. Avoid chart removal if useful; move or condense it without changing metrics/data semantics.

## 6. Retained routes outside the 43-board inventory

Use actual route inventory, templates and navigation rather than infer URL paths. Cross-check error pages (400/401/403/404/429/500/503 and database/PDF unavailable), contact/help/legal/accessibility/privacy/cookie/account and data deletion flows, password recovery/verify/reset, contributor upload/history, learning directory and subject-specific tracks (Python, algorithms, C/C++, Java, JS, cyber security, databases, web development, data science, ML, mobile, DevOps, IELTS and other actual catalog subjects), community reviews/feedback, official support invitation/ticket/article details, admin member/book edit and any current admin routes absent from images. Verify every retained route has an applicable shell and states; document redirects/deprecated routes and preserve intentionally removed navigation. Do not restore deprecated dashboards from stale screenshots without approval.

## 7. Functional and negative workflow matrix

All tests use isolated fixtures; never alter real production records. Discover current permissions from server code and tests rather than trusting role labels in a screenshot.

| Workflow | Positive evidence | Negative/failure evidence |
|---|---|---|
| Public auth | Guest login/register/verify/recovery and safe return path; logout | Wrong/expired code, repeated requests, session expiry, unverified access, open redirect |
| Account/privacy | Own settings, prefs, privacy, password, deletion request if supported | Other-user ID tampering, CSRF, stale session, unauthorized restoration |
| Catalog | Search/category/sort/filter/pagination, no broken links, real metadata | Invalid filter, empty, unavailable DB, long names, unsupported formats |
| PDF/library | Quick preview/read/download and legitimate history/favorite persistence | Invalid/missing PDF, unauthorized key, expired signed URL, HTML response blocked, retry |
| Contributor/admin upload | Safe file validation, progress, metadata edit/review/approval; final server status | Invalid signature/oversize/path traversal, duplicates, partial upload, repeated submission, unverified rights |
| Reviews/community | Valid create/edit/remove/reply, correct optional book link and attribution | XSS, invalid rating, cross-user ID, spam, moderator permissions |
| Notifications | Unread/list/detail/preferences with persistence | Other-user access, invalid destinations, privacy leakage, unavailable service |
| Learning/practice | Existing content, progress, practice, solution/hint if supported | Incorrect progress, unavailable exercise, unsupported live execution, resource leakage |
| Staff login/grants | Studio/Support-specific verified authentication and allowed operations | Guest/reader escalation, revoked/expired grants, Support-only → Studio, stale session |
| Book approvals/deletion | Correct state transition, scope, audit and effect | Concurrent/stale approval, double deletion, storage failure, invalid role, request replay |
| Support reply/ticket | Scoped list/detail, reply attribution, escalation/resolution | Other-agent/reader details, inappropriate grant, duplicate reply, unauthorized escalation |
| Help content | Draft → submitted → approved/published via real authorized process | Self-approval if forbidden, stale revision, unsafe markup, unauthorized publish |
| Account deletion/invite | Valid pending/scheduled/restored/cancelled/deletion states and grant workflow | Deadline/UTC mismatch, invite replay, unauthorized owner transfer/role assignment, data loss |
| Tracking/analytics | Correct period/denominator, real metrics and scope | Fake values, privacy leakage, unavailable queries, exports missing authorization |
| Cache/service worker | Public assets cached safely; private data no cross-user access | Logout/user switching, revoked grant, private response reused from cache |

Tie each test to actual existing route and test file. Prefer current suite and fixtures; add narrowly scoped missing regressions only under implementation approval. Record exact commands, revision, fixture environment, exit code, passed/failed/skipped counts and limitations. Historical logs are leads, not results. No production security probing or destructive checks. If a site-side mock cannot prove TiDB transactions/R2 scope/mailer delivery, mark provider-level test blocked until authorized isolated staging verification.

## 8. Accessibility and visual quality rubric (no fabricated scores)

| Test | Acceptance |
|---|---|
| Layout/reading order | Primary content and action clear; correct landmarks/headings; responsive DOM reading order coherent |
| Token consistency | Approved semantic colors, type, radii, spacing, focus, states; no disconnected themes or arbitrary icon styles |
| Contrast | WCAG 2.2 AA targets: normal text 4.5:1, large text 3:1, applicable non-text boundaries 3:1; measure actual colors both themes |
| Keyboard | Complete workflows without pointer; focus visible/not obscured; logical order; dialogs return focus and close safely |
| Screen reader | Labels, name/role/value, meaningful alt, live announcements and errors; table/chart alternatives; manual check |
| Zoom/reflow | 200% zoom, width 320 CSS px, long text, no unintended horizontal page scroll or clipped controls |
| Target size/motion | WCAG target-size minimum where applicable; practical 44px touch targets; reduced-motion support |
| States | Real loading, empty, unavailable, validation, permission, success and retry; visually and semantically different |
| Authentic content | Real measurements, correct title/cover/category; no invented provider or endorsement; no sample/mock data on production |

Use `PASS`, `NEEDS_WORK`, `BLOCKED` or `NOT_APPLICABLE` with evidence per dimension. Do not average severity into a numeric score that conceals blockers. Automated scanners complement, not replace, manual keyboard and screen-reader review.

## 9. Performance, SEO, ads and privacy gates

- Preserve static assets, URL/slug and SEO metadata contracts; test real public navigation and redirects, canonical/sitemap/robots, correct status codes and no indexing of private/staff surfaces. Public route redirects require separate approval if they change an established contract.
- Baseline/after measure representative public home/catalog/reader/learning and workspace pages under comparable fixture, viewport, browser, throttle and cache conditions. Record multiple samples, lab versus field distinction; target field 75th percentile LCP ≤2.5s, INP ≤200ms, CLS ≤0.1 when enough real field data exists. Lighthouse lab cannot certify field INP or availability. Investigate material regressions, preserve improvements; do not fabricate performance results.
- Use current local fonts/icons, reserved cover/ad dimensions, lazy loading appropriately, bounded page size and chart rendering, no unnecessary dependency or large scripts. Verify existing caching and private data isolation.
- Ads-only future monetization: no paid features, no fake ad placeholders on live site, no ads near download/navigation controls, no ad interruption of active quiz or staff/auth pages; consent and content rights before serving ads. Keep policy and implementation requirements distinct; AdSense approval unverified.
- Never collect more learner data merely to fill a dashboard. No sensitive fixture data/screenshots, no secrets in HTML/logs, restricted reports and exports. Validate actual policy/consent workflows before claims of compliance. Copyright/resource rights must be separately vetted.

Official verification pointers (not current certification): [WCAG 2.2](https://www.w3.org/TR/WCAG22/), [WAI APG](https://www.w3.org/WAI/ARIA/apg/), [OWASP Authorization](https://cheatsheetseries.owasp.org/cheatsheets/Authorization_Cheat_Sheet.html), [OWASP File Upload](https://cheatsheetseries.owasp.org/cheatsheets/File_Upload_Cheat_Sheet.html), [Core Web Vitals](https://web.dev/articles/vitals), [Google Search Central](https://developers.google.com/search/docs), [AdSense placement rules](https://support.google.com/adsense/answer/1346295).

## 10. Evidence templates

### Panel ledger example (placeholder only; fill actual values)

| Panel ID | Route/template | Role/fixture | Viewport/theme | Before/after | Functional and negative checks | Status | Revision |
|---|---|---|---|---|---|---|---|
| A04-upload-mobile | TBD from source | Authorized fixture | 390/light | TBD | select, validate, analyze, review, submit; invalid and denied checks | NOT_CHECKED | TBD |

### Finding ticket

```text
Finding ID: UI-____
Board / panel / actual route:
Severity and impact:
Revision, browser, viewport, theme, role, fixture:
Reproduction steps:
Expected (reference crop + layout section):
Actual (screenshot, console/test evidence):
Root cause (verified or hypothesis):
Minimal proposed change and affected components:
Security/data/SEO implications:
Approval requirement, rollback:
Retest evidence and status:
```

### Final acceptance report

```text
Scope and tested revision / worktree:
Reference archive hash and source paths:
Board totals: PASS / NEEDS_WORK / BLOCKED / NOT_CHECKED / APPROVED_DEVIATION
Constituent panel totals and excluded future features:
Retained route inventory and coverage:
Changed source files and shared-component blast radius:
Screenshots index (before/after, viewport, role, state, theme):
Test commands, exit codes, counts, failure evidence:
Accessibility and performance results + limitations:
Role, data integrity, privacy and copyright concerns:
Unresolved blockers / approved deviations / risk owner:
Release candidate decision and prerequisites:
Founder approval and rollback plan (if authorized):
```

## 11. Release gates and Codex action prompt

Before founder review: check the reference inventory and retained route inventory against actual source; verify every required panel and visual counterpart; demonstrate real function and negative checks; confirm no known material security/data loss regression, no fake content/metrics, no unapproved schema or dependency changes, no leaked secrets, no unintended URL breakage. Record unverified services, applicable policy review and all unresolved failures. Keep exact changed files and capture/test evidence. Release decision is separate; no merge, push, deploy, schema migration or production write authorized by this audit.

> Start with a READ-ONLY post-redesign audit. Read current agent/master policy, layout, design system, 43-reference prompt and this audit. Identify active repository/worktree and revision. Map the reference panels and retained routes to actual implementation, capture fresh baseline from safe fixtures, and classify gaps by severity with evidence. Revalidate historical task-hierarchy findings; prioritize actual upload, approvals, inbox, tickets, drafts and other critical workflows. Present a small corrective plan before edits unless the scope is already approved. Preserve the approved design and Python lesson shell, stack, data, auth and URLs. Do not add Synapse or another future feature in the redesign phase. After authorized changes, rerun relevant current tests including denied cases and compare NEW screenshots; report exact coverage, not just passing counts. Do not mark UI complete if a required panel remains unchecked or material acceptance criteria fail. Do not publish or deploy without explicit authorization.

---

## Appendix A — Original 15 November 2026 historical visual audit (preserved)

The following historical report is verbatim. Its earlier palette wording, "another design pass" recommendation and prior screenshot findings are contextual only. The current unified blue/white policy and no-unnecessary-redesign rule in sections 1–11 control this version. Do not execute historical instructions by themselves, assume old screenshots are present, or label their findings as newly verified.

# DocoDive UI/UX Visual Acceptance Audit

**Basis:** `DocoDive-screenshots.zip` (168 PNG images plus one index, including `before/` and `after/` 1440px / 390px light/dark captures). These are **synthetic local design previews**, not independently verified production screenshots or actual production metrics. Review performed 15 November 2026 using a contact-sheet scan of all 30 after-state desktop pages, representative full-size before/after comparisons, 12 primary mobile first-screen captures and selected full-length mobile/dark captures.

## Executive decision

**Visual status: NEEDS ANOTHER DESIGN PASS.** The project has valuable functional and responsive improvements. But the final images still look like a refined version of the existing minimal gray/white layout, rather than the previously approved more visually distinctive premium DocoDive SaaS concept. A chart or metric-strip added to every page does not by itself satisfy the requested design quality. **The biggest UX defect is placing large analytics sections above the task users came to perform.** This is observable in the captured screens; it is not evidence of broken backend code.

## What visibly improved

- The Admin sidebar no longer shows deprecated Learning Hub, Leaderboard, Reviews & Comments, Suggestions or Analytics pages.
- Support operations and support team management are visible under Admin Studio; Support has dedicated Tickets and Help Content navigation.
- Consistent metric strips and charts are present on many management screens.
- Mobile layouts stack cards without obvious horizontal viewport clipping in inspected samples.
- Light/dark screenshots show coherent surface and accent changes.
- Support Overview has ticket-focused summaries; Support draft, ticket and reader-support screens visibly exist.

## Prioritized findings (screenshot-grounded)

| Priority | Screenshot(s) | Finding | Required visual fix |
|---|---|---|---|
| P0 | `after/admin-studio-upload-1440.png`, `after/admin-studio-upload-390.png` | Upload chart and metric strip take the prime viewport. On desktop the upload dropzone begins close to or below the first screen; on mobile the actual select-PDF control occurs far below KPIs and chart (despite a 'Go to upload' link). | Make file selection and upload wizard the hero task. Put tiny KPI chips beside the header or a collapsible compact insight; put analytics after the form, or in a separate section, without eliminating relevant data. Modern drag-and-drop zone, readable metadata editor, validation, rights checkbox and distinct transfer/server states. |
| P0 | `after/admin-studio-pending-1440.png`, `after/admin-studio-pending-390.png` | Large Approval Queue chart pushes the pending review cards below the desktop fold and deep into mobile scroll. | Surface Pending Now and the first review card/preview immediately; position compact trend chart alongside KPIs or after queue, not between title and reviewer action. Use stronger PDF preview/metadata hierarchy and clear Approve/Reject actions. |
| P0 | `after/official-support-inbox-1440.png`, `after/official-support-inbox-390.png` | Metrics and trend dominate. Desktop lower inbox uses a narrow expandable record column while much horizontal space is unused; reply/details are not a persistent right pane. | Premium two-pane desktop inbox: searchable ticket/message list on left, selected conversation and reply composer on right; show current selection, type, status and last reply. Mobile: list-to-detail route/drawer, accessible navigation. Keep analytics compact, optional, and secondary. |
| P1 | `after/admin-studio-books-1440.png`, `after/admin-studio-users-1440.png` | New KPI+chart area is useful but pushes filters and main book/member directory below first desktop screen. | Compact 4-column KPI strip; chart no taller than appropriate; move Search/Filters and key rows closer to top; support filter drawer/card-based rows on mobile. |
| P1 | `after/admin-studio-deletions-1440.png`, `after/admin-studio-tracking-1440.png` | Good chart-first structure for Tracking, but deletion status tabs and queue are too far below analytics. | Keep Tracking's top summaries; for Pending Deletions surface urgent deadlines/status tabs and empty state earlier. Make destructive-action severity and exact UTC deadlines explicit. |
| P1 | `after/admin-studio-support-team-1440.png`, `after/admin-studio-support-content-1440.png`, `after/admin-studio-support-issues-1440.png` | Work-specific controls tend to appear after a full metric/chart section. | Owner-only invitation/access form should appear close to header; content review queue should be immediately actionable; escalated issue details and status control should outrank trend visualization. Preserve strict authorization. |
| P1 | `after/official-support-tickets-390.png`, `after/official-support-help-content-390.png` | Ticket form and Help draft creation appear below KPI and trend blocks. | On mobile put a prominent Create Ticket/New Draft action near title with quick access to existing queue. Collapsible analytics. Use simpler spacing and clear input hierarchy. |
| P1 | `after/admin-studio-dashboard-1440.png`, `after/official-support-1440.png` | Main Overview shows improved information hierarchy, but styling remains understated compared with approved premium concepts: small text, few accent areas, routine rectangular cards. | Build polished primary dashboard composition: stronger page-title typography, 4 concise metric cards, integrated chart + status/ring panel, purposeful quick actions, visually meaningful recent activity; consistent curated accent colors and icon tiles. Do not fabricate chart data. |
| P2 | `after/official-support-reports-1440.png`, `after/admin-studio-official-profile-1440.png` | Functionally reasonable layouts, but visual styling and hierarchy are still conservative. | Enhance report visualization, legends, hierarchy and compact comparison cards; refine official identity/profile treatment and separate high-risk owner controls clearly. |
| P2 | `after/admin-studio-login-1440.png`, `after/official-support-login-1440.png`, dark variants | Auth screens are tidy, distinct from workspace shell, and not the biggest visual concern. | Maintain current security and clarity; refine branding, labels, focus and responsive polish only after core workspaces. |

## Site-wide visual requirements

1. **Design system, not superficial CSS:** Refined premium SaaS identity using existing DocoDive teal primary, restrained violet for insights, meaningful green/amber/red statuses, precise spacing rhythm, consistent Lucide-style icon weights (reuse existing icons), readable typographic scale, balanced card borders/shadows and consistent controls. Avoid saturated dashboards, fake glass, random gradients or decorative clutter.
2. **Hierarchy per page:** User task comes first. Analytics is prominent on Overview, Tracking and Reports; compact or secondary on Upload, Approvals, Inbox, Tickets and Draft creation. Do not blindly enforce tall charts above every form.
3. **Density:** Desktop 1440: use available width intentionally, avoid huge empty cards or dead right columns. Keep high-frequency primary action above the fold. Mobile 390: reduce repetitive metric-card stacks and move actionable content sooner; preserve chart details lower down or in collapsible sections.
4. **Charts:** Display genuine source metrics in production; screenshot fixture patterns are synthetic and must never be mistaken for live values. Chart types and labels must match metric semantics. Provide exact-data alternative, state empty/loading/error honestly.
5. **Interaction states:** Hover/focus, disabled/loading, successful server confirmation, error text, empty/no-results, modal/drawer, success toasts and keyboard navigation. Check WCAG 2.2 AA, contrast, minimum touch-target expectations, reduced motion and 200% zoom.
6. **Workspaces:** Support-only users must not see or invoke Admin Studio; owner-only team invitation, approval workflow and grant controls remain server-gated. Move role-sensitive controls only after inspecting endpoints and tests. Never use visual changes to weaken permissions.
7. **Performance:** Keep existing Flask/Jinja/TiDB/R2 stack. Preserve measured improvements; optimize fonts, thumbnails, long tables and chart rendering without adding new packages without reason.

## Codex: strict continuation prompt

You are continuing work on the existing DocoDive codebase, worktree and uncommitted changes. Read both prior handoff PDFs, the user-approved premium DocoDive mockup images, `DocoDive-screenshots.zip` (real before/after screen captures) and THIS audit. **Do not mark the UI/UX complete yet.**

The 168 screenshots prove that many functional/structural changes are implemented; they also show that the visual design is still too close to the old dashboard, and on high-frequency workflow pages charts push the real work too far down. Your job is a **genuine, page-by-page premium SaaS redesign**, not another superficial metric-card pass.

**Execution order:**

1. Inspect current source, existing CSS variables and templating components, current branch/worktree, screenshots and routes. Build a page-by-page visual gap list; don't overwrite parallel work.
2. Fix task hierarchy **first** on Upload Book, Book Approvals, Community Inbox, Tickets, Help Draft, Books and Members. In particular: show upload dropzone early; pending review card early; Support Inbox desktop split list/detail with reply composer; Create Ticket/New Draft above secondary analytics. Keep charts in the page, but compact, optional, side-by-side or further down where appropriate.
3. Improve Admin Overview and Support Overview toward the approved concept: richer yet restrained icon/metric presentation, better type scale and composition, charts + adjacent operational cards, high-value quick actions, and polished empty/loading states.
4. Apply shared, accessible design tokens and consistent buttons/icons/cards, responsive navigation, filters, tables, forms, file-upload states, status badges, spacing and light/dark theme across **every retained route**. Refine other Admin screens (Deletions, Tracking, Official Account, Team Management, Content Approvals, Escalations, Moderation Audit, member activity/edit) and Support screens (Reports, Inbox, Tickets, FAQ drafts, Help, auth) without breaking features.
5. Run visual comparison in a browser at **1440px and 390px for each page**, plus 1280, 1024, 768 and 320 responsive checks and representative dark-mode states. Generate NEW before/after PNGs. Demonstrate primary actions in the initial viewport wherever practical; avoid unnecessary chart-induced scrolling. Check accessible keyboard focus and 200% zoom.
6. Test existing RBAC, Admin-only invitations, draft -> admin approval -> publish, book upload/approval, deletion and Support operations. Do NOT run destructive tests on real records. Preserve backend, API, auth, security and data. Flag production TiDB/R2 verification as blocked if credentials/staging are unavailable.
7. Deliver exact changed-file manifest, per-route screenshot index, a PASS/NEEDS-WORK visual rubric and actual test results. **Do not claim premium redesign completion merely because the site is responsive, a chart is present or tests pass.**

**Acceptance benchmark:** Compare each final desktop/mobile capture side by side with the previously approved premium DocoDive concept. A viewer should immediately see a coherent premium product with clear hierarchy, not merely the old white-card dashboard with analytics inserted above every page.

## QA boundaries

This is a **visual screenshot audit**. It does not independently prove deployed functionality, database/R2 cleanup, true permissions, live chart correctness, responsive behavior beyond captured images or performance. The pre/after images are local synthetic preview captures. No source files were changed as part of this audit.
