# DocoDive — Master Layout & Responsive Architecture

## Proposed educational workspace states

Preserve the existing three-column Python lesson shell, approved public reference order and mobile viewport space for content. The following extensions need separate design acceptance.

| Surface | Composition and states to review |
| --- | --- |
| Path and lesson | Desktop outline, focused lesson and resource/progress rail. Mobile outline disclosure and optional resource jump. Show prerequisites, reviewed examples, practice and resume with honest unavailable/empty states. Use readable copyable code and safe optional syntax color. |
| Assessment setup and attempt | Setup lists topic, time where applicable, mode and supported feedback policy. Attempt centralizes one question with answer labels, bounded navigation, save state and optional time cue. Mobile uses the same native controls. Announce save failures and expiry without timer chatter. Restore focus and answers on resume. |
| Results and revision | Show score with eligible denominator, attempts, explainable topic coverage, permitted rationale and a next action. Give explicit incompatible revision, skipped and insufficient evidence states, with a non-chart equivalent. No early answer key or unsupported mastery claim. |
| Private dashboard and planner | Desktop summary and filtered data region with useful next steps. Mobile shows resume and next task first, then accessible ranges, goals, topic performance, calendar, result links and revision history. Loading, empty, partial, stale, failure and privacy states share existing patterns. |
| Studio learning and integrity | Existing shell with draft/review/publication queues, revision compare, evidence-scoped correction and audited reason. Tables on desktop and priority fields with detail links on mobile. Invalid, denied, conflict, lock and retry states use task-specific guidance. |

> **Document:** `docs/LAYOUT.md`\
> **Version:** 1.0 · 2026-11-20\
> **Status:** Proposed consolidated layout contract for founder review; implementation and release status unverified.\
> **Product:** DocoDive · Powered by ProgrammingPioneer\
> **Scope:** Public website, signed-in reader, Learning Hubs, Community, Admin Studio, Official Support, shared UI and future modules.\
> **Business rule:** Free educational access, advertisement-only revenue, no paid plans or paid courses.\
> **Repository:** `D:\MY PROJECTS\PioneerDocoDive` (owner-supplied local path).\
> **Current work:** Existing 43-reference redesign is in progress or awaiting verification; do not restart or replace it.

## 1. Purpose and authority

This document defines WHERE each UI element belongs, HOW it reflows, HOW screens behave, and WHAT evidence is needed to accept a layout. It complements rather than replaces the product requirements, design tokens, reference boards and current implementation. Treat each screen/state as a real application workflow, not a static mockup.

The founder's long-term objective is a single worldwide learning platform: **Learn → Practice → Analyze → Improve**, with a free legally authorized library, existing Learning Hubs, Synapse integrated as an assessment module, and future learning analytics, CodeLab and intelligent tools. No new capability is authorized merely because it appears here or in a reference image.

### 1.1 Sources and evidence boundary

| Source | Purpose and evidence |
|---|---|
| `docs/DESIGN_SYSTEM.md` (recovered as `DESIGN.md`, version 1.0, November 15) | Unified blue/white brand, approved tokens, protected Python lesson shell and component rules. Inspect local version before merging. |
| `docs/design-reference/UIUX_MASTER_PROMPT.md` (November 16) | Exact 43-image manifest, page and state mapping, reference precedence, implementation and verification obligations. |
| `docs/design-reference/UIUX_BLUEPRINT.md` | Earlier A-to-Z design blueprint including future Synapse, global product layout and learning dashboard. |
| `docs/design-reference/DocoDive-UIUX-Visual-Audit-and-Codex-Action-Plan.md` | Historical review of workspace layouts; task-first changes and before/after evidence requirements. Not fresh runtime proof. |
| `Docodive UI Refrence(1).zip` | Original supplied archive. SHA-256 verified during preparation: `140c23432a930bcd8db6717d15e72e26c31cad32ac9c695269b23330009059e7`. 70,889,196 bytes, 46 entries (43 PNGs and 3 directories), 77,405,878 uncompressed bytes. Exact paths in sections 7–9 checked against archive inventory. |
| `1000593647.png` (latest shared homepage concept) | Blue/white concept with “Discover knowledge. Build your future.”, subjects, feature cards, Learning Hubs, Synapse and community. Visual direction/approved inspiration; sample books and copy are not availability or rights evidence. |
| Older homepage screenshot (November 19) | Earlier UI baseline showing library, search, category cards, recommendations, new arrivals, complete catalogue and footer. Not live verification. |
| Owner-supplied project tree (November 19) | File and directory names only, including existing learning, practice, account, admin, support, CSS/JS and regression test files. Actual source, route bodies, schemas, external deployments and current test results remain unverified. |
| `docs/PRD.md` | Product-planning draft; reconcile any assumptions with local source and owner decisions before implementation. |

The exact image-to-page mapping below is derived from the original November 16 handoff and checked against ZIP filenames. It is not a new full-resolution visual audit of every current application page. The actual live deployment and working tree were not inspected for this document. Do not infer implementation completeness from this file.

### 1.2 Conflict resolution

- Safety, legal obligations, current explicit founder instructions and approved task scope are highest priority. Follow applicable `AGENTS.md` and engineering rules. Then reconcile approved PRD, architecture and phase scope, design system, the specific reference mapping and existing layout. Code is evidence of actual behavior, not permission to silently change product intent.
- A dedicated state board wins over a generic board for that state. The protected edX-like Python lesson shell wins over broad marketing-page styling for lesson geometry. Preserve working routes, callbacks and role checks even when a board omits them.
- Use the approved shared semantic tokens and unified blue brand. A01/S04 auth accents and older purple/teal workspace boards supply composition and page-specific accents, not independent brand systems. If existing local approved decisions differ, document the conflict and obtain approval before global palette changes.
- **Homepage ordering conflict:** U08/U12 and the November 15 design system retain value bar, Book of the Day, recommendations, new arrivals, complete catalogue, Why DocoDive, reviews and newsletter. The latest shared concept places subjects earlier and features Learning Hubs/Synapse more directly. Adopt the latter as the proposed future composition in §6, but retain the currently approved U08/U12 implementation until the founder approves an explicit order change. Preserve full catalogue access and working features in either version.
- Do not copy another website, mockup values, commercial book covers or unlicensed visual assets into a production feature. Correct spelling and use actual product terminology and legal permissions. Do not change policy wording through UI polish.

### 1.3 Scope labels

| Label | Meaning |
|---|---|
| REF | Existing reference-directed surface; its current implementation/status requires verification. |
| EXISTING-EVIDENCE | File/template/test names exist in the supplied tree. Behavior is not verified by name alone. |
| PROPOSED | Layout extension or derived responsive treatment; not a new confirmed feature. |
| FUTURE | Product roadmap item, only implement after phase approval and prerequisite verification. |
| BLOCKED | Cannot verify, or a real feature/data/permission/asset dependency is unavailable. |

## 2. Global layout principle

One brand, three purpose-specific shells. The public website prioritizes reading and discovery; Admin Studio prioritizes controlled content and account operations; Official Support prioritizes conversations and support workflows. Shared typography, buttons, state semantics and accessibility apply everywhere, without forcing identical page geometry.

```text
DocoDive public shell                       Privileged workspace shells
┌──────────────────────────────────┐        ┌───────────┬────────────────────────┐
│ Brand | primary navigation | tools│        │ Sidebar   │ Breadcrumb | tools     │
├──────────────────────────────────┤        │ grouped   ├────────────────────────┤
│ Main: heading + primary task      │        │ role-     │ Page title / task CTA   │
│ Content grid / article / search   │        │ scoped    │ Task / table / detail    │
│ Contextual secondary content      │        │ routes    │ Secondary insights      │
├──────────────────────────────────┤        └───────────┴────────────────────────┘
│ Footer: resources/help/legal      │
└──────────────────────────────────┘
```

The first meaningful viewport must establish context and expose the primary permitted action. Do not push the workflow below decorative metric stacks. Maintain predictable reading order even when CSS columns rearrange. No unnecessary hero art on dense workflow pages.

## 3. Layout geometry and responsive grid

These dimensions normalize the supplied design system. Values marked proposed are practical initial targets, not measurements claimed from mockups. Reconcile with existing CSS tokens and actual browser measurements; never introduce a competing global reset simply to match these numbers.

| Property | Target / guidance |
|---|---|
| Public content max width | 1200–1320 CSS px; full-width hero background, constrained inner grid |
| Management content | Up to about 1440 CSS px for ordinary main workspace; dense tables can use more width with restrained line lengths |
| Header | Approx. 64–72 px desktop, compact mobile; no fixed height that clips zoomed text |
| Gutter | Proposed 16 px mobile, 24 px tablet, 32 px desktop (increase only when available) |
| Spacing scale | 4, 8, 12, 16, 20, 24, 32, 40, 48, 64 px (reuse existing semantic tokens) |
| Section separation | 48–64 px desktop, 28–40 px mobile, compact operational pages |
| Card gaps | 16–24 px desktop, 12–16 px mobile |
| Radius | 8 px small, 12–16 px normal surfaces, 20–24 px feature surfaces |
| Workspace sidebar | Proposed 240–272 px wide where space permits; active route and section labels visible |
| Course outline | Around 260 px desktop; protected Python shell; not a generic card grid |
| Context rail | Proposed 260–320 px; only when main content remains comfortably readable |
| Reading width | Proposed roughly 65–80 characters per line for long prose; code blocks can scroll internally |
| Book covers | Preserve intrinsic proportions using containment and consistent reserved cover area; no crop/stretch of informative covers |
| Interactive controls | Usually ≥44 px comfortable height; accessible labels, keyboard focus and spacing; WCAG target-size exceptions evaluated explicitly |
| Typography | Existing local font first; hero ~40–48 px desktop / 30–34 mobile; page title 28–34 / 24–28; body 16; metadata 13–14; readable at zoom |

### 3.1 CSS-pixel viewport matrix

| Range (proposed) | Composition |
|---|---|
| 320–479 | One primary column; no page-level horizontal scroll; mobile drawer and accessible bottom nav only where existing approved; 1–2 readable book cards depending on width |
| 480–767 | Up to two content columns, compact cards and controls; mobile filters/drawers remain appropriate |
| 768–1023 | Tablet: two/three cards if legible; workspace drawer or compact navigation; detail pane becomes separate section or view |
| 1024–1279 | Small desktop: persistent navigation only if content still fits; stack context rail below main content as needed |
| 1280–1439 | Normal desktop: multi-column catalog and task-specific split views; workspace main actions visible early |
| 1440+ | Full intended desktop layout; use extra width for meaningful columns not stretched paragraphs or giant whitespace |
| 1920/3840 | Wide-screen verification: sensible max widths, no over-stretch or excessively small relative text |

Test actual widths **320, 375, 390/393, 480, 768, 1024, 1280, 1440**, plus 1920/3840 wide checks where relevant. Also portrait/landscape, mobile keyboard, 200% zoom and reflow at narrow effective width. Board pixel size is not browser viewport size. Use mobile-first CSS and available content width, not device-name assumptions. Avoid fixed widths on flex/grid children; enable wrapping, `min-width: 0` and bounded internal overflow where necessary (code or wide data tables). Never use blanket `overflow-x: hidden` to conceal layout bugs.

### 3.2 Layout primitives (proposed conventions, not mandated new classes)

- Container: centered bounded max width, horizontal gutters and fluid main region.
- Stack: vertical logical sequence using token gaps; no arbitrary per-page margins.
- Grid: content-aware columns, consistent card rhythm; fit cards to minimum readable width.
- Split: primary pane + optional secondary pane; collapse in meaningful reading order.
- Rail: filters, course outline or context; sticky only if height and zoom allow. Must not trap keyboard or scroll.
- Workspace shell: shared sidebar, topbar, breadcrumb, main region, responsive drawer. Admin and Support navigation remain separately permission scoped.
- Action group: one primary action, secondary controls, separate destructive controls, wrap naturally rather than hide needed operations.
- Feedback region: contextual loading, empty, error and success state, with reserved dimensions where practical.

If equivalent classes/partials already exist, extend those. Prefer semantic HTML/CSS grid/flex over new libraries.

## 4. Shared component placement and behavior

| Component | Placement and layout contract | Interaction / data contract |
|---|---|---|
| Public navbar | Brand left, Library/Learning Hubs/Community/About middle, search/theme/bell/account or login/registration right. Compact mobile header with labeled drawer. | Active route and current identity; never expose unauthorized workspace links. Provide skip-to-content, accessible menus and Escape/focus return. |
| Sidebar | Workspace-specific grouped sections, icon plus label, clear active row, independent bounded scroll if needed; collapse to drawer on narrow widths. | Actual authorized route list; no fake settings, no role switching by client alone. |
| Breadcrumb / title | Above main task; title, short context, optional one primary CTA, secondary actions adjacent or overflow menu. | Actual hierarchy, semantic landmarks; long titles wrap; no dead back controls. |
| Search | Prominent within discovery hero or above results; search label/accessibility name, clear button, scope/filter if supported, submit. | Preserve query, sort and URL state, ignore stale responses, debounce only appropriate live search. |
| Filter bar | Before results on every layout, active chips and reset; desktop side rail for complex catalog; mobile sheet. | Apply/reset consistent with actual query, indicate count, preserve state on back; never display unsupported filters. |
| Book card | Reserved cover slot, category, title, author, availability/real metadata, primary Preview/Details, optional bookmark. | Real record/rights and permitted actions; cover fallback, no fake ratings, counters, licenses or download results. Avoid nested click targets and clipped hover transforms. |
| Learning card | Subject icon, title, outcomes/description, level/progress only where implemented, clear Start/Continue action. | Existing curriculum; no fake completions or certificates. |
| KPI | Small icon, label, value, date/scope, optional genuine trend. Compact row above chart or task as appropriate. | Zero vs unavailable distinct; no values from mockups, no misleading time/rate denominators. |
| Chart | On overview/report or supporting panel; title, units, period, legend, exact value alternative; fit width with reserved height. | Data consistent with filters, empty/error distinct, no implied correlation or causal claim. |
| Table | Search/filters and result count above; header/rows/pagination; meaningful row action menu. | Authorized row/export scope, stable sort, loading/empty/error; mobile card or labeled bounded horizontal scroller, column labels retained. |
| Form | Labeled fields grouped in task order; explanation near relevant controls; errors by fields; save/submit near end and accessible. | Native form contract, CSRF, server validation, preserve input on recoverable failures, prevent duplicate submits. |
| Modal/drawer/sheet | Center dialog on desktop, responsive dialog or bottom sheet/full screen on phone, scroll within if necessary. | Focus entry/trap/return as appropriate, Escape/back, aria labels, do not lose drafts, no screen-reader background interaction. |
| Avatar/badges | Circular avatar, fallback, one correct verified check near eligible identity, meaningful text where needed. | Server-derived badge eligibility and current actual role; never grant authorization by badge. |
| Notification | Bell popover anchored to header; full list with filters/status; narrow viewport overlay fits screen. | Real unread status and contextual authorized destination; mark-read reflects server result. |
| Toast/status | Near visible task; small nonblocking notification; persist serious errors inline. | Announce status accessibly; do not show success before server confirmation. |
| Skeleton | Mimic final regions, reserve size and avoid repetitive animation. | End on actual state; no fake percentages; respect reduced motion. |
| Footer | Resource/learning/community/help/legal links grouped; newsletter only if functioning; compact mobile columns or accessible accordions. | Real links; consent and unsubscribe; no fake social links or policy assurances. |

### 4.1 Component state checklist

For every control/surface, document applicable default, hover, focus-visible, active/selected, disabled, loading, success, empty, no results, validation error, permission denied, expired session, unavailable service, retry, offline/slow network and stale update states. Preserve drafts when safe. Do not present loading forever, leave controls disabled after a recoverable failure, or conflate zero data with query failure. Status color is supplemental to text/icon. Keep the same semantic state across light/dark/system modes.

### 4.2 Colors, icons and motion

Follow the [permanent icon and button rules](DESIGN_SYSTEM.md#strict-icon--button-consistency). Keep the referenced icon, label and interaction together when controls wrap or move. Compact layout may shrink the glyph before it shrinks a touch target. Verify visible focus, unclipped icons, and control clearance above the mobile dock at each supported width.

Place task controls close to the content they affect. Keep the first meaningful results or primary actions readily visible across desktop, tablet and mobile. Avoid repeated headings, large empty bands and extra surface layers. Use reserved image slots, article proportions that fit real content and subtle feedback that preserves reduced motion. Verify responsive layout, content clarity and performance in the same conditions before and after editing, and retain exceptions in the board ledger.

Use `DESIGN_SYSTEM.md` as token owner. Baseline design uses blue brand (`#2554E8` reference), navy headings, white/light tinted surfaces; restrained violet for insights and teal where explicitly sanctioned for Support. Existing dark and system theme semantics remain intact; test text, controls, charts, tooltips, overlays and cover fallbacks separately. Existing local Poppins and Phosphor/Bootstrap icon assets appear in the tree; inspect actual reference usage and licenses, do not download extra icon/font packages for superficial changes. Use meaningful icons with consistent optical size and accessible labels, no emoji navigation. Motion 120–220 ms for nonessential micro-interactions; `prefers-reduced-motion`; no layout-shifting transitions.

## 5. Navigation information architecture

The following names are logical, not invented verified endpoint paths. Codex must map to real Flask endpoint and template names. Do not rename routes or change shared links solely for cleaner labels. New routes are proposed only if no existing equivalent is suitable.

```text
Public
  Home / Library / All Subjects / New Arrivals / Recommendations
  Learning Hubs / Subject / Level / Lesson / Practice
  Community / Suggestions / Reviews / Leaderboard / Contributions / Badges / Guidelines
  Help / Contact / About / Legal
  Account: Sign in / Register / Verify / Recover
Reader (signed in)
  Profile / Edit / My Library / Favorites / History / Stats / Achievements
  Notifications / Preferences / Account settings / Deletion
  Future: Synapse history / My Progress / Learning Goals
Admin Studio (server-granted scope)
  Overview / Books / Upload / Approvals / Members / Tracking / Pending Deletions
  Official Account / Support Team / Workspace Access / Sessions
  Content Approvals / Escalated Issues / Moderation Audit / Existing authorized analytics
Official Support (server-granted scope)
  Overview / Community Inbox / My Official Replies / Tickets / Help Content / Reports
  Existing invitations / verification / session workflows
```

Desktop public menus expose only actual supported destinations. Mobile drawer groups Library, Learn, Community and Account; when bottom nav is used, keep one consistent set of high-frequency destinations (proposed Home, Library, Learn/Practice, Community/Account depending on approved shell). No duplicate conflicting navigations; preserve existing drawer and menu semantics. Admin and Support use different authorized menus and explicit workspace identity. Back navigation from a detail or sheet preserves filters, selected item and scroll when practical. No automatic redirect from guest to a private route without a clear sign-in handoff.

## 6. Homepage — latest visual direction and preservation

**Reference:** owner-shared `1000593647.png`, alongside U08/U12 and `DESIGN_SYSTEM.md`. The latest concept is a future layout option, while the existing approved reference order remains controlling during the ongoing redesign until approved to change. This is intentional: do not force another full redesign.

```text
[Brand]  [Library ▼] [Learning Hubs ▼] [Community] [About ▼]    [Login] [Get started]
┌────────────────────────────────────┬──────────────────────────┐
│ Free worldwide educational library │ Real/authorized book art │
│ Discover knowledge.               │ or optimized illustration│
│ Build your future.                 │                          │
│ Description + search + subject     │                          │
│ Popular topics                     │                          │
└────────────────────────────────────┴──────────────────────────┘
Browse by Subjects                             View all subjects
[Subject] [Subject] [Subject] [Subject] [Subject] [Subject]
[Book of the Day: cover + info + CTA]   [Structured Learning Paths]
New Arrivals                                    View all books
[Book] [Book] [Book] [Book] [Book]
Learning Hubs                                    Explore all hubs
[Python]              [Statistics]                [Web Development]
[Synapse: Learn. Practice. Improve.]                    [Try Synapse]
[Community CTA]                                      [Join Community]
Resources / Help / Legal / Newsletter (if valid)
```

### 6.1 Page regions and mobile order

| Region | Desktop / wide | Phone / tablet | Acceptance and constraints |
|---|---|---|---|
| Header | Horizontal nav, clear brand, guest or signed-in actions | Menu + brand + essential search/account; drawer with grouped destinations | No overflow at 320, correct auth state and focus. |
| Hero | Split text/search and illustration; balanced width; H1 first | Text, search, topic chips; art below or reduced if it harms first useful viewport | Search immediately usable; no hardcoded book counts or unsupported scopes; do not preload all decorative images. |
| Subject discovery | 4–6 cards if readable, view all | 2 cards or accessible rows; no tiny text; view-all reachable | Taxonomy, counts and topic names from actual source; filter action correct. |
| Book of Day / featured learning | Adjacent feature cards where appropriate | Stack, Book of Day action clear | Real selected resource, author/cover/details; no unauthorized PDF or misleading free label. |
| Recommendations | Curated row/grid, real recommender or honest generic label | Readable cards / accessible carousel with controls if needed | Preserve existing recommendation logic and full results. |
| New arrivals | Short curated row of consistent book cards | Stack/grid at actual readable size | Date/source and availability real; link to current catalog. |
| All Books | Complete searchable/paginated catalog (or approved visible entry to full catalog) | Full discovery access retained | Never remove existing full catalogue merely because image shows 5 titles. |
| Learning Hubs | Cards with real subjects and descriptions | Single or two columns; clear outcomes | No fake completion, subject or course not present. |
| Synapse | Distinct subtle violet banner with concise CTA | Stacked short text and prominent button | FUTURE: only enable once actual assessment module released; omit or feature-flag before that. |
| Value/community/reviews | Benefit strip or section; genuine voices if permitted; clear CTA | Compact and readable, no duplicate promotional blocks | Preserve relevant existing content; no fabricated testimonials or vanity metrics. |
| Footer/newsletter | Multi-column navigation and optional real signup | Stack columns or accessible disclosure | Use actual privacy/consent and unsubscribe; no unimplemented signup. |

Baseline U08 order to preserve until approval: navbar → hero/search/upload → benefit strip → Book of the Day → categories → recommendations → arrivals → Why DocoDive and library catalogue (keep existing agreed order) → community voice → newsletter → footer. Reconcile U08 board and `DESIGN_SYSTEM.md` ordering explicitly in the per-screen ledger. Do not add a new module/banner with a dead link. The pictured commercial textbooks are sample art, not permission to host/distribute them.

## 7. Public and reader — 21 exact reference boards

The following entries preserve the source board paths, subpanels and functional obligations. The detailed desktop/mobile layout is an implementation prescription derived from those boards and existing design documents; all routes and actual supported actions must be reconciled with source.

### U01 — Account settings

- **Archive path / board size:** `Userweb/DocoDive Account Settings Dashboard.png` · 1199 × 1312
- **Constituent panels:** Desktop account dashboard and mobile settings overview
- **Source obligations:** Profile rail and identity card. Account fields, password/security, preferences, privacy, connected accounts and deletion sections. Confirm supported settings and providers against existing handlers.
- **Desktop layout:** Profile/identity rail left; heading, account summary and grouped account/security/preferences/privacy/deletion sections in main. Put destructive actions in separate panel, not ordinary save row.
- **Mobile/tablet layout:** Identity summary then settings section list; individual sections expand or navigate, actions wrap; deletion requires a separate confirmation.
- **Release guard:** Do not enable connected providers or security toggles without valid handlers; preserve recovery and deletion workflow.
- **Evidence required:** actual route/template, permission scope, fixture/state, desktop and mobile screenshots, action/negative tests and any deviations in ledger. Status: unverified.

### U02 — Public sign-in and registration dialogs

- **Archive path / board size:** `Userweb/DocoDive Authentication UI Showcase.png` · 1448 × 1086
- **Constituent panels:** Desktop sign-in dialog and larger create-account dialog over dimmed home. Separate mobile sign-in and registration
- **Source obligations:** Brand header, close control, segmented sign-in/create-account switch, password visibility, remember-me, recovery link, verification submission, legal links and provider buttons. Preserve existing field contract and enabled providers.
- **Desktop layout:** Centered auth dialog over dimmed current page; brand/title and login/register switch, labeled fields, recovery/remember controls, submit, legal links and enabled provider row. Registration can be taller with internal scroll.
- **Mobile/tablet layout:** Full-height or bounded dialog with visible close/back, correct mobile keyboard behavior and inputs; no obscured submit.
- **Release guard:** Preserve existing return URL, verification and error states. Guest modal and standalone auth use same form contract.
- **Evidence required:** actual route/template, permission scope, fixture/state, desktop and mobile screenshots, action/negative tests and any deviations in ledger. Status: unverified.

### U03 — Book detail tabs and review composer

- **Archive path / board size:** `Userweb/DocoDive Book Details Tab Showcase.png` · 1536 × 1024
- **Constituent panels:** Three mobile panels for Reviews, Related Books and Write a Review bottom sheet
- **Source obligations:** Cover/metadata header, two-by-two primary actions, metadata strip, underlined tabs, review cards and related-book cards. Review sheet has rating, text, submit and close controls.
- **Desktop layout:** Use U17 desktop details shell; reviews and related tabs below core metadata/action area, reviewer composer adjacent/in dialog.
- **Mobile/tablet layout:** Cover/title block → compact 2×2 actions where readable → metadata strip → scrollable accessible tabs → tab body. Review composer as bounded bottom sheet with stars and text.
- **Release guard:** Review rating, text, owner/edit/delete scope, close and submit; show empty/invalid/server errors.
- **Evidence required:** actual route/template, permission scope, fixture/state, desktop and mobile screenshots, action/negative tests and any deviations in ledger. Status: unverified.

### U04 — All categories

- **Archive path / board size:** `Userweb/DocoDive Categories Responsive UI Mockup.png` · 1536 × 1024
- **Constituent panels:** Desktop category directory and mobile category list
- **Source obligations:** Illustrated hero and search, topic chips, icon/count/arrow cards, lower browse CTA. Desktop multi-column cards become readable mobile rows.
- **Desktop layout:** Illustrated directory hero + search → topic chips → multi-column category cards (icon/name/count/arrow) → browse CTA.
- **Mobile/tablet layout:** Compact hero and search → wrapping or scrollable chips → readable category rows; counts align without truncation.
- **Release guard:** Categories navigate real taxonomy; no sample counts or invented categories.
- **Evidence required:** actual route/template, permission scope, fixture/state, desktop and mobile screenshots, action/negative tests and any deviations in ledger. Status: unverified.

### U05 — Community suggestions

- **Archive path / board size:** `Userweb/DocoDive Community Suggestions UI.png` · 1672 × 941
- **Constituent panels:** Desktop and mobile suggestion list with expanded conversation
- **Source obligations:** Summary metrics, search, All ideas/Team replied/Most supported/Recent filters, sort, expandable suggestion cards, support counts and threaded Official replies. Includes deleted-user presentation.
- **Desktop layout:** Heading and compose action, compact metrics, search/filter/sort, full-width idea cards; expanded discussion beneath selected card, replies threaded, official identity near names.
- **Mobile/tablet layout:** Metrics compact, compose near heading, filter sheet/chips, stacked cards and expanded thread with limited indent.
- **Release guard:** Retain reply drafts and retry, deleted-user display, authentic support counts, no internal notes on public UI.
- **Evidence required:** actual route/template, permission scope, fixture/state, desktop and mobile screenshots, action/negative tests and any deviations in ledger. Status: unverified.

### U06 — Community leaderboard, contributions, badges and guidelines

- **Archive path / board size:** `Userweb/DocoDive Community UI Showcase.png` · 1536 × 1024
- **Constituent panels:** Four desktop pages and four corresponding mobile views
- **Source obligations:** Leaderboard podium and rankings. Contributions summary, statuses and activity tabs. Earned/locked/progress badges. Guidelines section navigation and mobile accordions. Preserve actual contribution and badge rules.
- **Desktop layout:** Leaderboard: podium then ranking table. Contributions: summary and filtered activity. Badges: earned/locked grid with progress. Guidelines: section navigation + readable article.
- **Mobile/tablet layout:** Compact podium/list, activity cards, badge grid and mobile accordions for guidelines. Keep full content available and keyboard accessible.
- **Release guard:** Actual ranking rules/tie behavior, visibility, contribution status and badge eligibility; do not infer progress or claims.
- **Evidence required:** actual route/template, permission scope, fixture/state, desktop and mobile screenshots, action/negative tests and any deviations in ledger. Status: unverified.

### U07 — Search results

- **Archive path / board size:** `Userweb/DocoDive HTML Search Experience Mockup.png` · 1672 × 941
- **Constituent panels:** Desktop global search results and mobile search
- **Source obligations:** Visible query with clear/submit, All/Books/Learning Hubs/Community tabs, mixed result rows, recent searches, trending topics, filters and sorting. Results follow search controls. Search domains depend on existing supported sources.
- **Desktop layout:** Search heading/input and visible query → domain tabs → filters/sort → mixed results with type and snippets; optional recent/trending rail.
- **Mobile/tablet layout:** Full-width search controls; scope tabs scroll or wrap; filters sheet; results below, recent/trending only when useful.
- **Release guard:** Keep URL/query and keyboard support, no private content leakage, honest unsupported search domain and no-results state.
- **Evidence required:** actual route/template, permission scope, fixture/state, desktop and mobile screenshots, action/negative tests and any deviations in ledger. Status: unverified.

### U08 — Public homepage

- **Archive path / board size:** `Userweb/DocoDive Learning Library Homepage.png` · 1024 × 1536
- **Constituent panels:** Full desktop landing-page composition
- **Source obligations:** Navbar, split illustrated hero, search/topic chips/upload action, three-benefit strip, Book of the Day, categories, recommendations, new arrivals, why-learn section, library covers, community voice, newsletter and multi-column footer. Preserve section order and functioning destinations.
- **Desktop layout:** Apply §6 baseline composition until order change approved. Preserve upload action if authorized, recommendations, all books, learning/community entries and footer.
- **Mobile/tablet layout:** U12 determines mobile sections and drawer; reduce decorative art and keep search first.
- **Release guard:** Use genuine records and valid routes; compare against current approved ordering, do not adopt new future banner prematurely.
- **Evidence required:** actual route/template, permission scope, fixture/state, desktop and mobile screenshots, action/negative tests and any deviations in ledger. Status: unverified.

### U09 — My Library statistics, achievements and badge settings

- **Archive path / board size:** `Userweb/DocoDive Library Badges Dashboard.png` · 1192 × 1320
- **Constituent panels:** Desktop stats and badge-settings page, mobile stats and mobile badge list/settings entry
- **Source obligations:** Profile sidebar, achievement banner, four metrics, activity mix, next actions, badge grid with state filters, visibility/progress/notification toggles. Badge counts contradict some drawn cards and must come from application data.
- **Desktop layout:** Personal library sidebar + achievement banner, summary KPI strip, activity distribution, next actions; dedicated badge settings with grid and toggles.
- **Mobile/tablet layout:** Stat cards 1–2 columns, progress and badge grid below, settings link followed by actual preferences.
- **Release guard:** All stats and earned/locked values from actual existing rules; privacy/notification switches persist only if implemented.
- **Evidence required:** actual route/template, permission scope, fixture/state, desktop and mobile screenshots, action/negative tests and any deviations in ledger. Status: unverified.

### U10 — Personal library page family

- **Archive path / board size:** `Userweb/DocoDive Library Dashboard Showcase.png` · 1536 × 1024
- **Constituent panels:** Desktop stats overview, mobile stats/achievements/favorites/settings, six lower page examples
- **Source obligations:** Lower examples cover Favorites, Downloads, My Reviews, Reading List, Achievements and Library Settings. Includes search/view modes, review edit/delete, reading-state tabs and download progress. Connect My Books and every existing sidebar destination.
- **Desktop layout:** Shared My Library rail, content header and filters; dedicated favorites/downloads/reviews/reading list/achievements/settings views, not a new separate account system.
- **Mobile/tablet layout:** Compact My Library nav or menu; record cards for book lists, review actions and progress with meaningful states.
- **Release guard:** Every existing sidebar destination reachable; distinguish download-link click vs completed download; preserve review actions and history.
- **Evidence required:** actual route/template, permission scope, fixture/state, desktop and mobile screenshots, action/negative tests and any deviations in ledger. Status: unverified.

### U11 — Explore the Library catalog

- **Archive path / board size:** `Userweb/DocoDive Library Desktop and Mobile UI.png` · 1536 × 1024
- **Constituent panels:** Desktop filter-sidebar/grid catalog and mobile list catalog
- **Source obligations:** Hero metrics, search, category chips, grid/list controls, category/language/format/price/rating filters, apply/reset, sort and pagination. Covers, bookmark, preview/details and real activity metadata. Supported formats and pricing derive from the product.
- **Desktop layout:** Catalog header, search and top-level chips; left filter rail; right toolbar count/sort/grid-list, card/list results, pagination.
- **Mobile/tablet layout:** Search → filter and sort controls → results; filter drawer with apply/reset; card/list layouts based on actual width.
- **Release guard:** Preserve query contracts, existing search/filter options, pagination; no paid filters/new formats by mockup.
- **Evidence required:** actual route/template, permission scope, fixture/state, desktop and mobile screenshots, action/negative tests and any deviations in ledger. Status: unverified.

### U12 — Homepage mobile behavior and drawer

- **Archive path / board size:** `Userweb/DocoDive Mobile Responsive Design Showcase.png` · 1024 × 1536
- **Constituent panels:** Long mobile homepage plus nine detail panels
- **Source obligations:** Detail panels show hero, categories, recommendations, arrivals, why-learn, library covers, community voice, newsletter and mobile menu drawer. Mobile examples mix compact multi-card rows and single-card carousels. Select by measured usable width and maintain accessible controls.
- **Desktop layout:** U08 counterpart; no independent desktop design. Compare app interior, not device-frame presentation annotations.
- **Mobile/tablet layout:** Header/drawer → hero → category tiles → recommendation/arrival sections → benefits/full library → community/newsletter/footer. Carousels only with accessible navigation.
- **Release guard:** Prevent overflow and clipped cards; all desktop destinations remain reachable; no fake phone bezel/status bar.
- **Evidence required:** actual route/template, permission scope, fixture/state, desktop and mobile screenshots, action/negative tests and any deviations in ledger. Status: unverified.

### U13 — New books catalog

- **Archive path / board size:** `Userweb/DocoDive New Books Catalog UI.png` · 1536 × 1024
- **Constituent panels:** Desktop new-arrivals grid and mobile list
- **Source obligations:** New-arrivals hero, search, filters, grid/list toggle, newest sort, result count, category tabs, New badges, bookmark/preview/details actions and pagination.
- **Desktop layout:** New-arrivals heading/hero, compact stats only if real, search/tabs/filter/sort, grid/list and result count, pagination.
- **Mobile/tablet layout:** Same catalog control sequence, responsive cards/list; New badge only if definition supported.
- **Release guard:** Actual date ordering, filter parity and real count; no duplicate catalog implementation.
- **Evidence required:** actual route/template, permission scope, fixture/state, desktop and mobile screenshots, action/negative tests and any deviations in ledger. Status: unverified.

### U14 — Notifications, detail and notification preferences

- **Archive path / board size:** `Userweb/DocoDive Notification-Settings UI Showcase.png` · 1536 × 1024
- **Constituent panels:** Two desktop panels and four mobile panels
- **Source obligations:** Desktop notifications and settings. Mobile list, notification detail, channels and preferences. In-app/email/browser options, topic toggles, frequency, save/reset and mark-read actions must reflect available delivery integrations.
- **Desktop layout:** Notifications list with type filters; separate preference view with channels, topics and frequency; save/reset in logical form footer.
- **Mobile/tablet layout:** List → detail as separate view/sheet; channels and preference controls single column.
- **Release guard:** Only supported delivery channels; preferences server confirmed and honored; no fake browser push.
- **Evidence required:** actual route/template, permission scope, fixture/state, desktop and mobile screenshots, action/negative tests and any deviations in ledger. Status: unverified.

### U15 — Notification center and bell popover

- **Archive path / board size:** `Userweb/DocoDive Notifications Dashboard Mockup.png` · 1536 × 1024
- **Constituent panels:** Desktop full page and compact popover, mobile full page and overlay popover
- **Source obligations:** Type navigation, unread indicators, state-colored rows, contextual destinations, unread count, mark-all-read, pagination and View All action. Complements U14 with actual bell interaction.
- **Desktop layout:** Full-page inbox type navigation and list; bell opens compact anchored popover with unread count, items and View all.
- **Mobile/tablet layout:** Fit popover within viewport or use accessible overlay; full page rows wrap with timestamp/status.
- **Release guard:** Mark-read and mark-all-read behavior, real unread counts and authenticated destinations, keyboard dismissal.
- **Evidence required:** actual route/template, permission scope, fixture/state, desktop and mobile screenshots, action/negative tests and any deviations in ledger. Status: unverified.

### U16 — Profile and edit profile

- **Archive path / board size:** `Userweb/DocoDive Profile Redesign Showcase.png` · 1672 × 941
- **Constituent panels:** Desktop profile/edit and mobile profile/edit
- **Source obligations:** Landscape cover, overlapping avatar, identity verification, stats, about-reader and achievements. Edit fields, bio count, photo, links/socials, interests and save/cancel. Keep public/private fields and current badge resolver correct.
- **Desktop layout:** Profile banner + overlapping circular avatar; identity/bio, meaningful stats, achievements; edit page main fields and side photo/public-preview panel.
- **Mobile/tablet layout:** Cover/avatar, name and identity then summary cards and achievements; edit form single column/photo early.
- **Release guard:** Correct public/private visibility, safe links and avatar validation, actual verified badge resolver, save persists.
- **Evidence required:** actual route/template, permission scope, fixture/state, desktop and mobile screenshots, action/negative tests and any deviations in ledger. Status: unverified.

### U17 — Book quick preview and full details

- **Archive path / board size:** `Userweb/DocoDive Python Book Experience.png` · 1536 × 1024
- **Constituent panels:** Desktop quick-preview overlay, full detail/About, Reviews and Related Books panels
- **Source obligations:** Cover/metadata, QR/share/library actions, read/details/download controls, metadata strip and tabbed content. Reuse existing preview API and PDF reader. Sample author, ratings, license and publication metadata require real values.
- **Desktop layout:** Quick preview dialog: cover + metadata/actions and tabs; full detail: breadcrumb, book hero, about/reviews/related sections, QR/share where supported.
- **Mobile/tablet layout:** Cover and title then usable action group; metadata below and tabs; U03 for review composition.
- **Release guard:** Keep preview open/reader handoff as current contract, errors and PDF availability, real book rights and review metadata.
- **Evidence required:** actual route/template, permission scope, fixture/state, desktop and mobile screenshots, action/negative tests and any deviations in ledger. Status: unverified.

### U18 — Python category/books

- **Archive path / board size:** `Userweb/DocoDive Python Books Redesign Showcase.png` · 1672 × 941
- **Constituent panels:** Desktop Python catalog and mobile counterpart
- **Source obligations:** Python hero/counts, horizontal topic navigation, four learning-path cards, filters, sort/view controls, book grid/list and pagination. Beginner/Intermediate/Advanced/Practice destinations connect to U19 and U20.
- **Desktop layout:** Subject hero and real counts, topic navigation, four level/practice entry cards; catalog controls and book grid/pagination.
- **Mobile/tablet layout:** Compact subject header, horizontally scrollable accessible tabs/stacked pathways, then results.
- **Release guard:** Actual course/level/practice links, no fabricated totals or separate duplicate taxonomy.
- **Evidence required:** actual route/template, permission scope, fixture/state, desktop and mobile screenshots, action/negative tests and any deviations in ledger. Status: unverified.

### U19 — Python lessons and practice resources

- **Archive path / board size:** `Userweb/DocoDive Python Learning Experience Mockup.png` · 1536 × 1024
- **Constituent panels:** Desktop beginner lesson plus practice configuration, with mobile counterparts
- **Source obligations:** Lesson uses course outline, central objectives/content/code/practice and progress/resources rail. Practice uses stats, level/topic/mode/difficulty controls and topic list. Preserve authored lesson content, hints, solutions and persisted progress.
- **Desktop layout:** Protected course outline left, lesson content center, progress/resource rail if enough room. Separate practice form with stats and level/topic/mode/difficulty controls, topic list below.
- **Mobile/tablet layout:** Outline drawer/accordion; lesson first; practice configuration stacked with feedback, not hidden below graphs.
- **Release guard:** Reuse actual authored content, hints, solutions and progress; preserve current practice routes and browser state.
- **Evidence required:** actual route/template, permission scope, fixture/state, desktop and mobile screenshots, action/negative tests and any deviations in ledger. Status: unverified.

### U20 — Python lesson shell

- **Archive path / board size:** `Userweb/DocoDive Python Learning Hub Mockup.png` · 1536 × 1024
- **Constituent panels:** Desktop three-column lesson and mobile lesson
- **Source obligations:** Expanded course navigation, active lesson, objectives, introduction, copyable code, hint/solution/run area, previous/next, progress ring and resources. Overlaps U19 and shows different example lesson totals. Use repository curriculum and progress keys.
- **Desktop layout:** Primary detailed edX-style lesson: outline, current lesson header/objectives/introduction, code, Try it yourself, hint/solution, previous/next; optional progress/resources rail.
- **Mobile/tablet layout:** Expandable course outline, lesson content in reading order, code bounded to internal scrolling, navigation at bottom.
- **Release guard:** Protected layout and current curriculum; run button only if execution capability is safe and supported.
- **Evidence required:** actual route/template, permission scope, fixture/state, desktop and mobile screenshots, action/negative tests and any deviations in ledger. Status: unverified.

### U21 — Recommendations hub

- **Archive path / board size:** `Userweb/DocoDive Recommendation Hub UI Mockup.png` · 1536 × 1024
- **Constituent panels:** Desktop recommendations with right rail and mobile counterpart
- **Source obligations:** Category tabs, course cards with continue/start/progress, book cards with library actions, learning path, trending, practice/projects/resources and preferences CTA. Use existing recommendation sources and supported content types.
- **Desktop layout:** Recommendations tabs → course cards and book cards grouped; right rail with paths/trending/practice/resources/preferences; Continue only for real progress.
- **Mobile/tablet layout:** Main relevant content first; contextual rail follows main sections; filter tabs wrap.
- **Release guard:** Actual recommendation sources, supported resource types and preferences; no personalization claim without backing data.
- **Evidence required:** actual route/template, permission scope, fixture/state, desktop and mobile screenshots, action/negative tests and any deviations in ledger. Status: unverified.

### 7.1 Additional retained public routes outside the specific boards

The uploaded tree contains `read_online.html`, `pdf_unavailable.html`, `help_center.html`, `contact.html`, `feedback.html`, multiple error templates, standalone account/recovery/verification forms, legal pages, user upload, learning directory and subject templates. These paths identify candidates, not verified endpoints. They are not exempt from design consistency just because no separate board exists.

| Surface | Layout contract | Guard |
|---|---|---|
| PDF reader | Focused minimal topbar: back/title, page/zoom controls, permitted download/open actions; PDF viewport, clear loading/unavailable/fallback; mobile controls do not obscure page content | Existing reader/delivery contract, authorization, actual PDF state, safe links, no ads in active reader controls; accessible HTML alternative where available, not blanket claim that PDFs cannot be accessible |
| Reader upload | Task-first heading, file picker/dropzone, progress and editable metadata/cover, rights confirmation, review and submit | Existing allowed file size/kinds and storage workflow, duplicate and invalid-file states, content approval |
| Auth/recovery | Same auth component family, standalone recover/verify/reset and expired-session state; clear back and contextual error | Existing secure token/session contracts and no account enumeration |
| Help/contact/feedback | Search or topic navigation if implemented; readable article or grouped labeled form; response state | Actual routes, consent and submission outcomes |
| Legal/consent | Readable constrained document, headings/anchors, account deletion instructions and consent controls where applicable | Preserve reviewed legal wording; verify real consent/retention behavior; owner review for policy changes |
| 400/401/403/404/429/500/503 | Brand-consistent error panel, relevant plain-language explanation, safe return/retry/help action | Correct HTTP status; no private exception/SQL/secret leak, don't redirect every failure to home |
| Learning directory and all subject/level routes | Shared learning shell and book/practice entry; protected authored content and subject identifiers; consistent nav | Do not recreate existing catalogs or practice engines; map and test all implemented subjects |

## 8. Admin Studio — 15 exact reference boards

Only authorized users may enter Studio. Treat visible roles and destructive controls as server authorization reflections. Use overview-style charts on Overview and Tracking; task-first geometry on Upload, Approvals, Deletions and review pages. A03 is two pages; A08 and A13 include multiple lifecycle states.

### A01 — Admin Studio sign-in and verification

- **Archive path / board size:** `Admin/DocoDive Admin Authentication Redesign.png` · 1448 × 1086
- **Constituent panels:** Desktop login and verification, plus two mobile counterparts
- **Source obligations:** Blue/teal/lavender split auth cards, explanatory illustration, email/password, visibility toggle, six-digit code, resend feedback and navigation. Screenshot states five-minute codes, three attempts, 60-second resend and five sends/hour. Verify actual configured limits.
- **Desktop layout:** Framed blue/lavender Studio shell with book branding, complementary reference illustration or verification emblem to the left, and the sign-in or verification card to the right.
- **Mobile/tablet layout:** Single-column form with a login-only art strip, one accessible one-time code input, native resend/timing and an internal back link.
- **Release guard:** Never adopt example OTP limits as config; verify server attempt/expiry/cooldown and actual current grants.
- **Evidence:** All four original panels compared with Edge captures. Cooldown recovery and the native verification form passed with disposable credentials. Owner visual acceptance, authorized staging delivery and assistive technology remain pending.

### A02 — Admin Studio overview and shared shell

- **Archive path / board size:** `Admin/DocoDive Admin Studio Dashboard Overview.png` · 1536 × 1024
- **Constituent panels:** Desktop overview and mobile dashboard
- **Source obligations:** Grouped sidebar, breadcrumb/search/theme/notifications/account toolbar, gradient hero with account metadata, four metrics, activity chart, publication ring, quick actions, queues, recent books and mobile bottom navigation.
- **Desktop layout:** Role-scoped sidebar and searchable top bar → welcome and current Studio access → four KPI tiles → activity chart, publication status and quick actions → task queues and recent books → recorded book audit.
- **Mobile/tablet layout:** Tablet keeps the icon rail. Mobile has a compact header, two-by-two KPI cards, stacked chart/publication/actions, and recent records in reflowing rows. The fixed Overview, Books, Upload, Users and More bar reserves space below content. More and the header menu share the keyboard-accessible Studio drawer. The access summary and catalogue search remain available when space is limited.
- **Release guard:** All metrics scoped and labeled; workspace links reflect real role; no fake business numbers.
- **Evidence:** Local reference, interaction and regression findings are in [the A02 coverage entry](DOCODIVE_VISUAL_COVERAGE.md#a02--studio-dashboard-and-shared-shell--26-november-2026-pkt). Owner review and deployment-level verification remain open.

### A03 — Support-team session history and workspace access management

- **Archive path / board size:** `Admin/DocoDive Admin Studio Interface Suite.png` · 1536 × 1024
- **Constituent panels:** Two desktop pages and two mobile counterparts
- **Source obligations:** All Sessions History has session metrics, charts, workspace/member/reason/date filters, table, export and pagination. Manage Access has grant counts, member list, grant/update/revoke and audit entry points. This is a two-page board despite its generic filename.
- **Desktop layout:** Sessions: header, metrics/trend, workspace/member/reason/date filters, table/export. Access: grant counts, member list, grant update/revoke with audit entry.
- **Mobile/tablet layout:** Sessions as accessible records or bounded table, filters drawer; access member details with clearly separate actions.
- **Release guard:** Owner/authorized grant scope and session export validation, revocation on next request, no bearer tokens in table.
- **Evidence required:** actual route/template, permission scope, fixture/state, desktop and mobile screenshots, action/negative tests and any deviations in ledger. Status: unverified.

### A04 — Admin book upload workflow

- **Archive path / board size:** `Admin/DocoDive Admin Studio Upload Workflow.png` · 1536 × 1024
- **Constituent panels:** Desktop upload/review form, mobile upload step and mobile review step
- **Source obligations:** Upload/extract, review and publish stepper. Dropzone, file/progress row, editable metadata and cover, analysis/guidance rail, cancel/draft/review actions. Sample 500 MB PDF and 10 MB cover limits and AI labels require source validation.
- **Desktop layout:** Task-first header → stepper → visible dropzone/file row, metadata/cover editor, analysis/guidance rail; primary review/publish control based on state. Charts secondary.
- **Mobile/tablet layout:** File select accessible immediately; step-by-step form, metadata and preview stack; explicit upload/processing/validation states.
- **Release guard:** Validate actual file limits, no fake AI result, preserve partial-failure/retry, approval and publication authority.
- **Evidence required:** actual route/template, permission scope, fixture/state, desktop and mobile screenshots, action/negative tests and any deviations in ledger. Status: unverified.

### A05 — Admin users and member activity

- **Archive path / board size:** `Admin/DocoDive Admin Studio User Management Dashboard.png` · 1536 × 1024
- **Constituent panels:** Desktop user directory and member activity, four mobile directory/activity views
- **Source obligations:** Directory metrics, status tabs, search/filters, import/add/export controls and pagination. Member profile/role entry, activity tabs, charts, daily activity and private account details. Preserve permissions and existing identity rules.
- **Desktop layout:** User directory title/actions → compact metrics → tabs/search/filter → table and pagination. Member detail header, profile/status, activity tabs and authorized private details; supporting chart.
- **Mobile/tablet layout:** Directory cards and filter sheet; member detail separate view with activity and allowed edit actions.
- **Release guard:** No unsupported import/bulk add, private data limited to authorized scope, permission changes audited.
- **Evidence required:** actual route/template, permission scope, fixture/state, desktop and mobile screenshots, action/negative tests and any deviations in ledger. Status: unverified.

### A06 — Book approvals and submission review

- **Archive path / board size:** `Admin/DocoDive Book Approvals Dashboard.png` · 1536 × 1024
- **Constituent panels:** Desktop approval dashboard, mobile list and mobile submission review
- **Source obligations:** Metrics, approval activity and status distribution, All/Pending/Approved/Rejected tabs, filters/table and review action. Detail includes file/page metadata, expandable book/cover/analysis sections, approve and reject.
- **Desktop layout:** Pending review task visible early; compact stats; status tabs/filter/table or cards; selected submission detail/preview metadata with actions; trends secondary.
- **Mobile/tablet layout:** Queue list → item review, readable file metadata, expandable sections, permitted approve/reject action near task.
- **Release guard:** Accurate states, prevent concurrent double decision, preserve R2/content and audit outcomes; no fake success.
- **Evidence required:** actual route/template, permission scope, fixture/state, desktop and mobile screenshots, action/negative tests and any deviations in ledger. Status: unverified.

### A07 — Admin books across publication states

- **Archive path / board size:** `Admin/DocoDive Books Management Showcase.png` · 1448 × 1086
- **Constituent panels:** Desktop All Books, Approved, Pending Review and Rejected. Mobile All Books and Pending Review
- **Source obligations:** Catalog table, filters, stats, insights and recent uploads. Pending actions include approve/request changes/reject. Rejected shows reasons, notes and reopen/delete examples. Counts and allowed transitions come from existing workflow.
- **Desktop layout:** Books catalogue header/upload, status tabs, search/filter/sort, actionable table; insights lower/side. All/Approved/Pending/Rejected use same shell.
- **Mobile/tablet layout:** Status controls before card rows or bounded table; detail or menu for actions.
- **Release guard:** Preserve edit/read/delete/reopen only if existing state permits. Real status and reason; no destructive default.
- **Evidence required:** actual route/template, permission scope, fixture/state, desktop and mobile screenshots, action/negative tests and any deviations in ledger. Status: unverified.

### A08 — Help-content revision approvals

- **Archive path / board size:** `Admin/DocoDive Content Approval States Showcase.png` · 1672 × 941
- **Constituent panels:** Five desktop states and five corresponding mobile states, plus workflow annotations
- **Source obligations:** Pending Review with selected revision detail, Approved, Published Versions, Changes Requested and Rejected. Preserve review/revision/version history, reason feedback, audit links and separate approval/publication permissions.
- **Desktop layout:** Help content review queue early; status tabs Pending/Approved/Published Versions/Changes Requested/Rejected; split list and revision detail/time line; approve/publish separate.
- **Mobile/tablet layout:** Queue → selected revision and history → authorized actions, back to same filter.
- **Release guard:** Distinguish draft/revision/version, no support self-approval unless explicitly permitted; real decision history.
- **Evidence required:** actual route/template, permission scope, fixture/state, desktop and mobile screenshots, action/negative tests and any deviations in ledger. Status: unverified.

### A09 — Escalated issues populated list and detail

- **Archive path / board size:** `Admin/DocoDive Escalated Issues Dashboard Mockup.png` · 1536 × 1024
- **Constituent panels:** Desktop issue dashboard with selected detail, mobile list and detail
- **Source obligations:** Gradient hero, four status metrics, activity/type charts, filters/table, priority labels and selected issue actions. Resolve/assign/reject and new-escalation/export examples must use established permissions.
- **Desktop layout:** Issue heading/create if valid, compact status metrics; filters/list with selected detail panel, priority and workflow actions; trend/type charts secondary.
- **Mobile/tablet layout:** Status tabs and filtered issue cards first, selected detail with timeline/actions.
- **Release guard:** Existing assign/resolve/reject/escalate transitions only, audit and user scope correct.
- **Evidence required:** actual route/template, permission scope, fixture/state, desktop and mobile screenshots, action/negative tests and any deviations in ledger. Status: unverified.

### A10 — Escalated issue status and empty states

- **Archive path / board size:** `Admin/DocoDive Escalated Issues Dashboard Showcase.png` · 1536 × 1024
- **Constituent panels:** Four desktop states and four mobile counterparts
- **Source obligations:** Open, In Progress and Escalated empty queues. Resolved contains one removal request, timeline and summary. Explicit empty-chart treatment. Complements A09 with sparse real-world states.
- **Desktop layout:** Reuse A09 shell for Open/In Progress/Escalated/Resolved. Zero queues get purposeful empty state; selected resolved record shows timeline.
- **Mobile/tablet layout:** Same tabs and empty states; resolved detail separate view.
- **Release guard:** Never render invented issue or chart points; zero and unavailable separate; no wrong status actions.
- **Evidence required:** actual route/template, permission scope, fixture/state, desktop and mobile screenshots, action/negative tests and any deviations in ledger. Status: unverified.

### A11 — Moderation audit and removal detail

- **Archive path / board size:** `Admin/DocoDive Moderation Audit Dashboard Showcase.png` · 1672 × 941
- **Constituent panels:** Desktop audit dashboard, mobile overview and mobile removal detail
- **Source obligations:** Audit metrics/chart, community-record type/ID lookup, recent removals, decision timeline, record details, staff reference and email delivery status. My Official Replies link. Never expose secret bearer tokens through displayed audit identifiers.
- **Desktop layout:** Audit header/lookup (type/ID), compact metrics, record list; selected record detail, actor and decision timeline, delivery state.
- **Mobile/tablet layout:** Lookup followed by audit cards, separate detail view; long identifiers wrap.
- **Release guard:** No secret tokens; read-only audit except allowed workflow entries; export scope and official actor attribution.
- **Evidence required:** actual route/template, permission scope, fixture/state, desktop and mobile screenshots, action/negative tests and any deviations in ledger. Status: unverified.

### A12 — Official account identity and ownership

- **Archive path / board size:** `Admin/DocoDive Official Account Dashboard.png` · 1536 × 1024
- **Constituent panels:** Desktop official account, mobile overview and mobile edit profile
- **Source obligations:** Representative identity, public profile/edit actions, books/comments/points, activity and owner-only transfer with repeated username confirmation. Keep ownership transfer, grants and current identity resolver semantics.
- **Desktop layout:** Official identity/profile card, real activity/stats and edit link; owner transfer in isolated clearly labeled high-risk section.
- **Mobile/tablet layout:** Identity summary, allowed edit action, then stats and transfer section only for authorized owner.
- **Release guard:** Repeated confirmation and server authorization for ownership transfer, preserve current badge/grant rules.
- **Evidence required:** actual route/template, permission scope, fixture/state, desktop and mobile screenshots, action/negative tests and any deviations in ledger. Status: unverified.

### A13 — Pending account deletions

- **Archive path / board size:** `Admin/DocoDive Pending Deletions Dashboard.png` · 1536 × 1024
- **Constituent panels:** Desktop dashboard, mobile overview/request detail and six lower lifecycle panels
- **Source obligations:** Pending Requests, Awaiting Approval, Scheduled Queue, Restored, Cancelled and Retention Archive. Request/reason/UTC eligibility columns and approve/cancel/reject controls. Sample 15-day grace and retention examples require current policy validation.
- **Desktop layout:** Deletion queues/status tabs and urgent timing early; compact stats, filters/table; selected request detail with allowed actions and retention info.
- **Mobile/tablet layout:** Lifecycle tabs → request cards → separate detail showing exact eligibility/time/reason; dangerous actions separated.
- **Release guard:** Actual policy times, UTC and localized display as appropriate; approve/cancel/reject/restore only from valid state.
- **Evidence required:** actual route/template, permission scope, fixture/state, desktop and mobile screenshots, action/negative tests and any deviations in ledger. Status: unverified.

### A14 — Support team management and invitation

- **Archive path / board size:** `Admin/DocoDive Support Team Dashboard.png` · 1536 × 1024
- **Constituent panels:** Desktop team dashboard, mobile overview and mobile invite
- **Source obligations:** Teammates/invitations/sessions/grants, sign-in chart, access breakdown, team list, invite form, recent sessions, access audit and activity trends. Sample 48-hour invitation rule requires validation. Session history/manage access link to A03.
- **Desktop layout:** Team/permissions header with authorized invite action early; compact counts, member/invite list, access summary and session/audit links; charts lower.
- **Mobile/tablet layout:** Invite action prominent; compact member cards, invite form single column, session history dedicated view.
- **Release guard:** Owner-only actions as defined by source; verify actual invitation TTL, grants, expiry and revocation.
- **Evidence required:** actual route/template, permission scope, fixture/state, desktop and mobile screenshots, action/negative tests and any deviations in ledger. Status: unverified.

### A15 — Admin user tracking

- **Archive path / board size:** `Admin/DocoDive User Tracking Dashboard.png` · 1536 × 1024
- **Constituent panels:** Desktop tracking dashboard, mobile overview and mobile recent activity
- **Source obligations:** Page responses, reading opens, download links and active members, activity/type charts, recent/by-member/reading/download/engagement tabs, filters, member rows and export. Preserve event definitions and measured scope.
- **Desktop layout:** Tracking overview with real metric scopes and period, charts as main content, then event-type tabs/filter/table/export.
- **Mobile/tablet layout:** Compact metrics and charts with exact data alternative; recent activity timeline or cards.
- **Release guard:** Define page response, reading open, download-link and active time separately; minimize private activity exposure.
- **Evidence required:** actual route/template, permission scope, fixture/state, desktop and mobile screenshots, action/negative tests and any deviations in ledger. Status: unverified.

## 9. Official Support — 7 exact reference boards

Official Support is a distinct permission-scoped workspace under one DocoDive identity. Do not allow a Support-only grant to enter Studio, and do not grant privileges from a UI badge. Use a shared shell but separate navigation, data scopes and escalation path.

### S01 — Official Support community inbox

- **Archive path / board size:** `Support Team/DocoDive Community Inbox Redesign.png` · 1672 × 941
- **Constituent panels:** Desktop split conversation workspace, mobile list and mobile conversation detail
- **Source obligations:** Suggestions/Reviews/Questions tabs, search/status/time filters, selected record, reply history, official reply composer, refer-to-Studio and removal-request actions. Internal-note/rich-editor examples require existing data and visibility support.
- **Desktop layout:** Compact inbox banner and four recorded metrics above the split workspace. Search, typed filters and conversation list stay on the left. Reader identity, related book context, recorded messages, linked tickets and the reply composer stay on the right.
- **Mobile/tablet layout:** Tablet retains the split where it fits. Mobile uses a list and a separate detail view with filter-preserving Back. The fixed Overview, Inbox, Tickets and Reports shortcuts reserve space below content. The reply action moves to the composer in the document flow.
- **Release guard:** Real support reply actor; refer/removal request only as granted; internal notes not public; preserve drafts and deduplication.
- **Evidence:** [S01 coverage](DOCODIVE_VISUAL_COVERAGE.md#s01--official-support-community-inbox--26-november-2026-pkt) records the local comparison, supported scope and open decisions. Owner visual acceptance is separate.

### S02 — Official Support help content

- **Archive path / board size:** `Support Team/DocoDive Help Content Dashboard Mockup.png` · 1536 × 1024
- **Constituent panels:** Desktop help-content dashboard, mobile overview and mobile create article
- **Source obligations:** Metrics, All/Published/Pending/Drafts/Archived tabs, article filters/list, FAQ/Guide/Article create form, quick actions, performance and categories. Connect editing and submission to A08 revision workflow.
- **Desktop layout:** Help Content heading and actions, knowledge-base banner and four recorded totals, then the filters and paginated article table beside quick creation and links. Recorded revision activity and article-type counts sit below.
- **Mobile/tablet layout:** Reflow the article table into records and keep article creation reachable above the mobile shortcuts. The dedicated create/edit form has the existing article types, title, plain-text content and native save/submit controls in the document flow.
- **Release guard:** Connect to A08 review lifecycle; no fake WYSIWYG, unauthorized publication or performance data.
- **Evidence:** [S02 coverage](DOCODIVE_VISUAL_COVERAGE.md#s02--official-support-help-content--26-november-2026-pkt) records the three panel comparisons, actual supported fields and open decisions. Owner visual acceptance remains separate.

### S03 — My Official Replies

- **Archive path / board size:** `Support Team/DocoDive Official Replies Dashboard.png` · 1536 × 1024
- **Constituent panels:** Desktop replies list and selected detail, mobile list and detail
- **Source obligations:** All/Suggestions/Reviews/Questions filters, reply history and linked original content, metrics, pagination, edit/copy-link and new/export examples. Preserve actual actor attribution and My scope.
- **Desktop layout:** My Official Replies header/filter → list with selected detail showing original context, reply history and permitted edit/link actions.
- **Mobile/tablet layout:** Filtered reply list → detail; clear back and pagination.
- **Release guard:** Preserve My scope and staff attribution. No unrestricted export/other staff access by UI alone.
- **Verified local layout:** `/official-support/my-replies` uses a desktop split, a dedicated detail on tablet and mobile, native search/type/date filters, bounded pagination, a private copyable link, and separate edit and delete-confirmation states. Mobile keeps bottom Support shortcuts and access to the shared drawer. The A12 badge uses the recorded public author and current representative policy.
- **Reference acceptance:** The S03 visual coverage ledger records the comparison, unsupported export and engagement controls, and owner review pending.

### S04 — Official Support sign-in and verification

- **Archive path / board size:** `Support Team/DocoDive Official Support Login Flow.png` · 1536 × 1024
- **Constituent panels:** Desktop teal sign-in, mobile sign-in and mobile verification
- **Source obligations:** Teal/cyan support-specific hero, email/password, remember-me, sign-in code, invitation explanation and back link. OTP entry/resend/countdown. Keep verified-user plus current-grant checks.
- **Desktop layout:** Standalone Support sign-in shell, approved page-specific accent treatment; credentials/verification form with explanation and back link; not Admin screen.
- **Mobile/tablet layout:** Centered brand, teal controls and waves, single-column sign-in and six visual code cells with one native OTP input. The new-code link returns to credential verification. The mockup's inline countdown and remember-me require a separately approved authentication contract.
- **Release guard:** Current grant and verified-account checks on server; no privilege escalation or invented OTP limits.
- **Evidence:** All three original panels compared with Edge captures. Verified-account sign-in, the new-code path and rate-limit feedback passed locally. Owner visual acceptance, authorized staging delivery and assistive technology remain pending.

### S05 — Official Support reports

- **Archive path / board size:** `Support Team/DocoDive Reports Dashboard Overview.png` · 1199 × 1312
- **Constituent panels:** Desktop full reports page, mobile overview and report detail
- **Source obligations:** Period/workspace/member filters, ticket/help metrics, ticket trends/type donut, community activity, content performance, recent actions, reader activity and insights. Export/schedule examples need capability validation. All values are runtime data.
- **Desktop layout:** Reports header/period filters → concise KPI → ticket trends/type chart and community/help performance → recent actions/details; export if supported.
- **Mobile/tablet layout:** Period filters and summary first, then responsive chart and data views; report detail separate if needed.
- **Release guard:** Use real denominators/filter scope, authorized exports; schedule only if supported, no fixture data in production.
- **Verified local layout:** `/official-support/reports` uses the operational board composition with a native period and assignment form, ticket charts, Community bars, content leaders, paginated ticket activity, insights and reader counters. Mobile uses the Support shortcuts and a dedicated report detail. Ticket actions stay in their existing S06 views.
- **Reference acceptance:** The S05 visual coverage ledger records the desktop and mobile evidence, aggregate-only CSV, unavailable measurements and owner review pending.

### S06 — Official Support tickets

- **Archive path / board size:** `Support Team/DocoDive Support Tickets Dashboard.png` · 1536 × 1024
- **Constituent panels:** Desktop tickets dashboard with create form, mobile overview and mobile new ticket
- **Source obligations:** Status metrics, ticket trends/type chart, All/Open/In Progress/Escalated/Resolved tabs, filters/table, title/type/priority/description form and quick actions. Preserve existing detail/conversation and escalation routes.
- **Desktop layout:** Task-first header/Create Ticket → status tabs/filter → ticket list and selected detail/form; compact analytics lower.
- **Mobile/tablet layout:** Create Ticket near top; status filter and ticket cards, separate new-ticket form with fields in order.
- **Release guard:** Preserve existing conversation and escalation policy, valid types/priority, no duplicate ticket on retry.
- **Evidence required:** actual route/template, permission scope, fixture/state, desktop and mobile screenshots, action/negative tests and any deviations in ledger. Status: unverified.

### S07 — Official Support overview

- **Archive path / board size:** `Support Team/gofullpage-127-0-0-1-5000-admin-studio-verify-2026-11-16-00_19_52.png` · 1672 × 941
- **Constituent panels:** Desktop Support Overview, mobile overview and mobile Community Inbox
- **Source obligations:** Filename says admin-studio-verify but visible content is Support Overview. Metrics, support activity, issue mix, suggestions/reviews/questions, rankings/book insights and reader activity. Use as the Support dashboard reference, with S01 defining detailed inbox behavior.
- **Desktop layout:** Official Support Overview shell: header/quick actions, concise metrics, support activity/issue mix, inbox/tickets/knowledge tasks and relevant activity.
- **Mobile/tablet layout:** Quick actions and inbox links near header, compressed metrics and charts below; S01 handles inbox detail.
- **Release guard:** This board is Support Overview despite admin-like filename; use authorized scope, no duplicated privileged workspace.
- **Verified local layout:** `/official-support/` renders the four ticket state cards, activity and issue charts, compact inbox previews, rankings, reader activity and staff-specific quick actions. `/official-support/?view=inbox` is the mixed preview shown on S07. It opens individual conversations and the full S01 workspace through existing links.
- **Shared shell:** Authenticated Support routes use named sidebar destinations and preserve list/detail active states. S06 and the dashboard use the shared mobile shortcuts. S01–S05 preserve their board-specific navigation and the S04 guest shell remains separate. The coverage ledger includes all seven local states and pending decisions.

## 10. Cross-reference sequencing and task-first rules

| Family | Primary reference / related detail |
|---|---|
| Home/auth | U08 desktop, U12 mobile, U02 auth; §6 latest concept requires ordering decision |
| Discovery | U11 catalog; U04 categories, U13 arrivals, U18 subject, U21 recommendations, U07 search |
| Book | U17 desktop, U03 mobile tabs/composer, existing reader and preview workflows |
| Learning | U20 protected lesson shell, U19 practice, U18 entry |
| Reader account | U10 library family, U09 badges/settings, U16 identity/edit, U01 account |
| Community | U06 multi-page, U05 suggestions, U15 notification/popover, U14 preferences |
| Studio | A01 authentication, A02 shell, A05 directory/member activity, A15 tracking |
| Content | A04 upload, A06 approvals, A07 catalog states; A08 help revision workflow (not same as book approval) |
| Moderation | A09 populated escalations, A10 sparse states, A11 audit; A13 account deletions separate |
| Staff | A12 owner identity/transfer, A14 invitations/team, A03 sessions/access |
| Support | S04 auth, S07 shell, S01 inbox, S03 replies, S06 tickets, S02 help content linked to A08, S05 reports |

Specific corrections from the historical visual audit must remain visible in the acceptance ledger: file selection before analytics on upload; pending queue before large trend chart on approvals; persistent usable desktop Inbox split with composer; create-ticket/new-draft controls near heading; compact book/member filters and rows; deletion queues prioritized; chart-heavy overviews only where analytical task demands it. Do not declare premium layout finished just because a chart was added or a test passed.

## 11. Role and workflow layout boundaries

This is a **proposed visual boundary matrix**, not a verified permission list. `RBAC.md` must record exact server checks from routes/services/tests. Default deny any unverified privilege or object access. All state-changing actions re-check identity, ownership, CSRF, scope, valid workflow state and relevant grants on server.

| UI family | Principal / scope to verify | Visible controls |
|---|---|---|
| Public discovery | Guest or permitted reader | Books/subjects/learning/help/community read only as permitted |
| Personal workspace | Authenticated authorized owner; verified where required | Own profile/settings/library/progress; own uploads/reviews per policy |
| Contributor | Existing user role/capability | Submission and own status; never direct publish by reference alone |
| Official Support | Current Support grant, verified account if required | Assigned or otherwise authorized inbox, replies, tickets/help drafts, reports |
| Admin Studio | Current Studio grant | Approved management and moderation actions within granted scope |
| Official owner | Current owner and exact owner-only policy | Ownership transfer and sensitive grants/invitations/review actions only as implemented |
| Dual grant / revocation | Both current grants, expiry/revocation checked independently | Separate workspaces; no inherited privilege because one menu displays |

For a hidden button, verify direct request denial as well. For a visible button, verify successful action and persistence. Badge colors are display semantics only; preserve actual Gold/Blue eligibility resolver, role revocation and account-deletion restrictions. No private account fields in public markup, search indexes, cached pages, exports or client-side payloads.

### 11.1 Workflow layouts and safe feedback

| Workflow | UI order | States / guards |
|---|---|---|
| Upload | Choose file → inspect/validate → metadata/cover → rights confirmation → review/queue | Invalid/oversized, duplicate, processing, failed transfer/retry, pending, approved/rejected; no public access before authorized publication |
| Book moderation | Queue → select preview → exact action → confirmation/result → updated queue | Valid workflow status, concurrent actions and storage/audit handling; no stale action on removed resource |
| Help article | Draft → submit review → decision → publish if authorized | A08/S02 linked revisions/history; changes requested, rejected, published states distinct |
| Support conversation | List → detail → reply/referral → server result → updated timeline | Draft retention, idempotent response, removed original context, delivery failure and retry |
| Ticket | Create → list/detail → assigned/in progress/escalated/resolved as source allows | Valid priority/state, scope and separate escalation; preserve filters and return context |
| Account deletion | Request → approval/queue → restoration/cancellation/retention according to policy | Exact policy and time source; approval, cancellation, irreversible action confirmations; no mockup retention promises |
| Staff access | Invite → accept/verify → current grant → revoke/update | Real expiry, revocation, audit and owner policy; no secret invite token displayed |

No workflow should claim success until the backend responds. If a partial failure is recoverable, show which step actually completed and a safe retry action; do not encourage repeated destructive clicks. Use actual server transitions, never invent states based on reference labels.

## 12. Learning Hubs and future Synapse integration (FUTURE, phased)

Learning Hubs and practice engines already have file-name evidence in the supplied project tree. Do not start a second parallel learning system. Audit current `learning_content.py`, `learning_tracks.py`, `learning_catalog/`, subject templates, `_topic_practice_engine.html`, `practice-activity.js` and `topic-practice.js` and related tests before deciding what Synapse adds. Preserve authored lessons, current progress keys, existing practice entry points and protected U19/U20 geometry. Reuse DocoDive account and approved design system; no separate forced login or second database merely for UI integration.

### 12.1 Learning shell (protected + proposed extension)

```text
Desktop
┌───────────────┬───────────────────────────────────┬─────────────┐
│ Course outline│ Lesson title / duration / objectives│ Progress   │
│ Current topic │ Explanation / examples / code       │ Resources  │
│ Lesson list   │ Try it yourself / hints / solution  │ Related    │
│ Level nav     │ Previous / Next / approved practice │ (optional) │
└───────────────┴───────────────────────────────────┴─────────────┘
Mobile: title → course outline disclosure → goals → lesson → examples → practice → next → related
```

At smaller desktop, context rail drops below article rather than crush the text. Keep course outline separately navigable, active item clear and accessible, no auto-scrolling that loses keyboard focus. Existing code examples use horizontal internal scroll, copy with confirmation, wrapping prose. Run actions require a verified capability. All learning pages should share the appropriate lesson-specific components, not marketing cards.

### 12.2 Synapse proposed screen family

| Screen | Desktop layout | Mobile behavior and acceptance |
|---|---|---|
| Entry/discovery | Brand-consistent page header → subject/level/topic filters → practice cards → recent history if authorized | One-column or two-column readable subject cards; meaningful empty state; only released subjects |
| Quiz setup | Subject context, actual question count, mode/difficulty, instructions, accessible timing description, Start | Single-column controls, validation, consistent question bank scope |
| Active practice | Focused header: topic, progress and optional timer; main question with semantic answer group; navigation/submit; optional question index on wider screen | Question content first; answer options full-width, action reachable without covering content; visible timer only when applicable; no trapped navigation, use leave confirmation if necessary |
| Resume/connection state | Resume attempt if supported; network/status message and recovery action | Preserve server attempt according to contract; no fake score or claim of saved state; server authoritative timing |
| Results/explanation | Score summary with actual denominator → objective/topic breakdown → answer explanations → next recommended lesson/practice | Accessible tables or stacked rows; correct/incorrect labeled beyond color, no answers leaked before permitted submission |
| Attempt history | Search/filter if needed, chronological attempted quizzes, status and score | Readable list/cards; only own or explicitly authorized results |
| Analytics | Compact metrics, trend chart + exact numbers, topic performance with sample sizes, actionable next steps | Charts stack, labels wrap; insufficient data state instead of claims of mastery |
| Admin question bank | Task-first question list, status/filter, editor/preview, validation, review and publish | Separate edit view on mobile; rights, source, correctness and audit required |

No ads on active assessment or controls. Server scoring and answer release rules, attempt concurrency/idempotency, question-bank rights and versioning, and actual API contracts must be defined in PRD/architecture/API and approved. Synapse should not be represented as a secure high-stakes exam/proctoring solution without new evidence and requirements. Future public homepage Synapse CTA only when destination is available.

### 12.3 Later feature layout families (not current implementation)

| Future feature | Placement | Constraints |
|---|---|---|
| Student progress | My Library/learning workspace: learning and quiz summary, time range, next actions, accessible trend breakdown | Privacy by default; no exposing individual marks publicly; denominators and low-sample warnings |
| Structured courses | Learning Hub directory → level/outline → lesson → approved practice → progress | Reuse current learning templates and catalog; no paid gate or false certifications |
| Study Tools | Learning tools directory, labeled calculator form/input → output/explanation | Accessible inputs, correct units/range validation; no misleading estimates |
| CodeLab | Exercise instructions, editor, run/submit (only when safe backend exists), output and tests; desktop split, mobile tab/stack | No arbitrary code execution on production Flask process; isolated sandbox, resources/quotas/access controls approved first |
| AI Tutor | Contextual lesson help, accessible conversation and cited sources if supported; compact sidebar/dedicated view | Cost and rate limits, consent/privacy, safe fallback and clearly uncertain answers; never send secret/private data without authority |
| Multilingual | Existing layout with translation-ready text and locale switch, language choice persisted if supported | English first as proposed; Urdu/RTL and others only after actual content support; no fake translated pages |
| Global search | Reuse U07 for approved indexed public books/hubs/practice/community | Respect scope and private content, avoid duplicate canonical pages |

## 13. Advertising layout (ads-only business model)

Advertisements never outrank a legitimate educational action. They are optional page regions, **off until approval and privacy/content readiness**. Integrate with current tokens/containers; never add blank ad boxes or dead buttons as if monetization were active. Reserve space for configured slots to minimize layout movement; do not let ads obscure navigation or controls. Clearly label placements as advertisements, distinct from recommendations/content.

| Surface | Proposed default |
|---|---|
| Public approved original articles, browse pages and long learning content | Limited responsive slots separated from navigation, CTA and primary educational actions; test with and without ad fill |
| Homepage | Optional bounded region between completed content sections only after placement review |
| Book pages | Only policy-eligible, rights-cleared pages; ads visibly separate from Read/Preview/Download |
| Active PDF reader, quiz/test, login, verification, recovery, private Admin/Support | Ads off by default; protect focused/privileged workflows |
| No-fill, ad blocker, consent denied or network error | Content remains usable; no misleading ad substitute, no forced consent to read unless lawfully required service policy |

No incentivized clicks, disguised download links, fake traffic or ad impressions. Review actual Google Publisher/AdSense policies and applicable privacy/consent/CMP requirements before enabling. No numerical RPM or revenue guaranteed. Refer to `BUSINESS_MODEL.md` and `PRIVACY_COMPLIANCE.md` for approved commercial and legal rules.

## 14. Accessibility, localization and UX quality requirements

- Target WCAG 2.2 AA and verify with manual and automated tests. Use page landmarks, semantic headings, skip link, accessible names, programmatic labels, native inputs, visible focus and logical DOM order. Controls remain operable without hover or color alone. Contrast targets are 4.5:1 normal text and 3:1 large text; verify relevant non-text contrast as well.
- Dialog/sheet: focus enters meaningful control, trapped only in true modal, Escape and focus returned on close, body scrolling restored; keyboard/viewport resize does not hide submit. Avoid inaccessible custom radio/checkbox/select replacements.
- Data grids: table captions/headings, scope, sort announcement, accessible pagination and equivalent mobile card labels. Charts provide text/table summary and real data, not solely canvas pixels.
- Text and code: allow browser zoom, wrapping, user font preferences, reduced motion and keyboard scroll; avoid clipped fixed-height cards, truncation of important labels and nested page scroll. PDF content accessibility depends on document structure; provide accessible alternatives where practical.
- International-ready: Unicode, localization-friendly strings, logical CSS properties for potential RTL, sensible long-text expansion, timezone/locale display consistent with server timestamps, correct page language/direction. Do not pretend untranslated content is available. Preserve current approved default theme.
- All icons, cover art/fonts and visual assets must have permission for use, correctly attributed where required; use fallback rather than fabricated book data.

## 15. Performance and SEO layout protections

Keep actual server-rendered meaningful content and route semantics. Prefer existing local CSS/JS assets and lazy-load noncritical covers. Reserve dimensions for images/charts/skeletons/ads; optimize large visual assets; keep hero search interactive without loading all books or charts. Use pagination and bounded results. Avoid hidden expensive chart renders on task screens or repeatedly attaching global listeners. Never publicly cache authenticated HTML, private PDFs or user-specific results. Check service-worker cache isolation after logout/revocation and cache version updates if necessary.

Proposed field performance goals, subject to measurement: LCP ≤2.5 s, INP ≤200 ms, CLS ≤0.1 at 75th percentile, across mobile/desktop as applicable. Lighthouse lab scores are not a substitute for real-user measurements. Record baseline, scope, environment and before/after. Preserve actual URL paths, canonical metadata, indexable headings, sitemap/robots, redirect contracts and analytics events. Do not index account pages, private workspaces or private results. Confirm load/JS/DB/storage behavior against existing stack rather than assuming layout fixes prove performance.

## 16. Implementation boundary — actual repository tree evidence

The owner-supplied November 19 tree includes the following path families. They are **inspection anchors**, not assertions about function definitions or behavior. Do not move files or introduce a new frontend framework just to match this document.

| Layout concern | Observed files/directories to inspect |
|---|---|
| App/route discovery | `app.py`, `account_routes.py`, `admin/admin_routes.py`, `admin/studio.py`, `team_workspace.py`, `support_operations.py`, `studio_auth.py` |
| Public shell and card primitives | `templates/user/base.html`, `index.html`, `books.html`, `_book_card.html`, `_featured_book.html`, `_site_footer.html`, `_learning_menu.html`, `_community_menu.html`, `_account_menu.html`, `templates/shared/` |
| Design tokens and theme | `static/css/tokens.css`, `design-system.css`, `site-shell.css`, `theme.css`, `theme-switch.css`, `responsive.css`, `admin-tokens.css`, `workspace.css`, `static/js/theme-init.js` |
| Discovery / book reader | `templates/user/book_detail.html`, `read_online.html`, `pdf_unavailable.html`, `static/js/pdf-reader.js`, `library-refresh.js`, `static/css/book-cards.css`, `preview.css`, `reading-controls.css`, `pdf_delivery.py` |
| Profile/auth/account | `templates/user/auth.html`, `_auth_modal.html`, `account_settings.html`, `user_profile.html`, `edit_profile.html`, `preferences.html`, `user_favorites.html`, `user_history.html`, `user_stats.html`, `reader_settings.py`, `reader_signup.py`, `account_lifecycle.py`, `account_store.py` |
| Learning/practice | `learning_content.py`, `learning_tracks.py`, `learning_catalog/`, `templates/user/learning_directory.html`, `learning_hub.html`, `_lesson_base.html`, `_structured_track.html`, `_topic_practice_engine.html`, `python/`, `learn_universal/`, other subject directories; `static/css/learning*.css`, `practice.css`, `topic-practice.css` |
| Admin Studio | `templates/admin/admin_base.html`, `admin_dashboard.html`, `admin_books.html`, `pending.html`, `deletions.html`, `admin_users.html`, `tracking.html`, `support_team.html`, `support_moderation.html`, `admin_official_profile.html`, auth templates and shared admin partials; `admin/` modules |
| Official Support | `templates/team/base.html`, `dashboard.html`, `tickets.html`, `ticket.html`, `my_replies.html`, `help_articles.html`, `help_article.html`, `login.html`, `verify.html`, `invitation.html`; `team_workspace.py`, `support_operations.py` |
| Loading/notifications/community | `static/css/loading.css`, `notifications.css`, `community.css`, `static/js/notifications.js`, `notification-menu.js`, `suggestions.js`, `community-moderation.js`, `action-progress.js`; `templates/shared/_skeleton.html`, `_page_skeleton.html`, `templates/user/_notification_menu.html` |
| Security/continuity | `admin/security.py`, `password_security.py`, `database_resilience.py`, `static/js/csrf.js`, `static/sw.js`, `migrations/`, existing legal templates |
| Test/verification anchors | `tests/test_design_tokens.py`, `test_ui_polish.py`, `test_navigation_loading.py`, `test_page_skeletons.py`, `test_learning_experience.py`, `test_topic_practice_engine.py`, `test_pdf_reader_controls.py`, `test_admin_studio.py`, `test_support_operations.py`, `test_team_routes.py`, `test_security_regressions.py`, `test_seo.py` plus entire discovered suite |
| Evidence and tooling | `docs/DESIGN_SYSTEM.md`, `docs/design-reference/`, `docs/superpowers/plans/`, `deliverables/`, `scripts/ui_preview.py`, `scripts/appearance_audit.py`, `scripts/local_route_audit.py` |

Inspect the local tree again: names may have changed in the ongoing worktree. File names alone do not prove a feature is implemented. Secret-bearing `.env`, `.env.prod`, SQL backups, production slug exports, logs and private deliverables must not be copied into UI docs/assets or public commits. Review ignore/tracking safely; do not delete them or change credentials merely because the tree lists them. The local `DESIGN_SYSTEM.md` existed before the newly created docs; preserve and consolidate instead of overwriting.

## 17. Reference coverage ledger (mandatory)

**STRICT Reference-Lock Mode.** For all 43 boards and every depicted panel, preserve reference composition, section order, layout ratios and interaction patterns. Before editing, inspect the original and current render and record a mismatch per meaningful component. Submit actual screenshots and width-normalized comparisons. Record any reflow, accessibility, security or data exception with the closest feasible alternative. Owner review is a separate acceptance gate. [Reference acceptance workflow](MASTER_EXECUTION_PROMPT.md#strict-reference-lock-mode)

Maintain one ledger in the established documentation location (proposed `docs/design-reference/LAYOUT_COVERAGE.md`, merge if equivalent already exists). One row per distinct reference panel/state, not merely per filename; include inferred counterpart states. Use exact paths from §§7–9. Don't mark a board PASS if only one panel was implemented.

| Field | Required content |
|---|---|
| Ref ID / panel ID | e.g. U03-Review-Mobile, A08-ChangesRequested-Desktop, S01-Thread-Mobile |
| Source board / crop | Exact ZIP path, crop bounds of application interior, not surrounding device presentation frame |
| Logical target / verified route | Real Flask endpoint, URL/method, template, role and workflow state |
| Data source / controls | Actual model/query/API/form validation; real fixture, ownership/scope and supported actions |
| Layout | Width/height CSS px, theme, device scale, relevant shell/components and intentional deviations |
| Evidence | Before/after screenshots, test names/commands, run timestamp, tested revision and result |
| Status | NOT_CHECKED / IMPLEMENTED_UNVERIFIED / NEEDS_WORK / PASS / BLOCKED / APPROVED_DEVIATION |
| Pending | Missing data/permission/capability, priority, next action and owner approval if needed |

Example (illustrative only): `U20-lesson-desktop | actual route TBD | 1440px | light | NOT_CHECKED | map current learning routes before testing`. Never use mock data from this document as production data or mark a fixture as production result.

## 18. QA and release acceptance gates

### 18.1 Visual and interaction checks

- Map every U01–U21, A01–A15, S01–S07 and all constituent panels, plus retained routes from §7.1. Capture desktop at 1440 and mobile at 390 (or closest relevant specified viewport); test remaining breakpoints and representative dark/light/system states and zoom. Record actual browser dimensions. Capture both normal and edge states; inspect before/after image interiors side by side. Do not show screenshot of opaque mockup instead of actual running UI.
- Check top navigation, header, button hierarchy, field alignment, cards, consistent radius/spacing/typography, readable content, unclipped hover/focus, no off-screen controls, table/card pagination, chart labels, mobile drawer/sheet and safe-area clearance. Compare long titles, blank data, huge numbers, long translations and slow responses.
- Test keyboard navigation, meaningful focus, contrast, screen-reader announcements, reduced motion, form error association, no accidental action through backdrop, touch targets and 200% zoom. Include manual tests; an automated scanner does not establish full compliance.
- Exercise real interactions: guest to reader handoff, verification/recovery, preview/read/download, search/filter/sort/back, upload, reviews and suggestions, preferences/notification changes, course/practice progress, admin queues and support reply/ticket workflows. Preserve working route contracts and persisted state.

### 18.2 Security and data checks

Use disposable fixtures and non-production storage/DB or approved staging. No destructive testing on actual users/books. Test authorized and denied paths for each affected feature: ID swap/object ownership, Support-to-Studio access, expired/revoked grants, CSRF, XSS rendering, unsafe URLs, upload type/size and storage access, concurrency, duplicate submit, stale workflows, token expiry and cache isolation. Verify session and role boundaries in actual server code; HTML-only tests are insufficient. Test blocked/expired/deleted states in UI without leaking private details. If local substitute cannot verify TiDB/R2/delivery behavior, report specific unverified dependency and staging follow-up.

### 18.3 Definition of done per screen

- Real route/template and approved source panel mapped; all supported actions work as described and no unauthorized action succeeds.
- Desktop/mobile captures manually inspected; applicable states, responsive and theme checks recorded, no unresolved material visual mismatch or clipped primary action.
- Real data/empty/error behavior, existing workflow/SEO/account continuity, no fabricated capabilities and no unapproved policy changes.
- Current relevant regression and negative tests actually run and evidence attached, or explicit BLOCKED status (never claim pass based on historical counts).
- No critical security/data-loss regression; review necessary performance and accessibility checks; documentation and coverage ledger updated.
- Founder approval for material deviations, out-of-scope backend changes, release/merge and production operations. No production deployment authorized by this file.

### 18.4 Completion report format

Record branch/worktree and revision, exact changed files, all 43 board statuses including panels, remaining retained routes, screenshots by state/viewport/theme, test commands and observed outcomes, performance measurements with scope, accessibility issues, approved deviations, unresolved risks and rollback/release prerequisites. Historical screenshot or test logs do not prove current pass. Never report production success without current authorized evidence.

## 19. Execution sequencing for Codex

1. **Read and reconcile** `AGENTS.md`, approved PRD, architecture, phases, local design system, original 43-reference handoff, blueprint and this layout file. Verify current worktree/branch/status and approved pending tasks. Record conflicting values—especially homepage ordering and actual tokens—without destructive edits.
2. **Inspect and map** each page/role to real source and baseline with disposable data. Reuse existing coverage ledger and prior deliverables rather than generating parallel documentation unnecessarily.
3. **Finish current approved redesign** with targeted corrections, no broad CSS reset, no new feature implementation. Prioritize actual incomplete tasks: upload, approvals, inbox, ticket/draft, catalogue/users if audit shows problems. Maintain protected Python lesson design. Do not start Synapse until current approved redesign has passed review and stabilization/phase requirements.
4. **Verify integrated release** via current regression suite, targeted browser captures, accessibility/security and staging verification as permitted. Identify unverified dependencies. Ask for explicit merge/deployment permission and backup plan for risky changes.
5. **Extend in approved future phases** using the same shells and tokens, starting from actual existing Learning Hubs/practice. Implement Synapse only after approved scope, data model, security and tests. Add content, SEO, monetization, CodeLab, AI and localization in their agreed phases, not all at once.
6. **Update docs** only when changes are approved and verified. Maintain one canonical `LAYOUT.md`, one design-token contract, one coverage ledger, and versioned evidence. Keep this document as a stable layout policy, not a duplicate implementation backlog or test log.

### Codex instruction (copy-ready)

> Read `docs/LAYOUT.md`, `docs/DESIGN_SYSTEM.md`, `docs/design-reference/UIUX_MASTER_PROMPT.md`, `docs/design-reference/UIUX_BLUEPRINT.md`, the visual audit, current `PRD.md`, applicable agent instructions and existing source. Reconcile this layout with the ongoing approved 43-reference redesign. Perform read-only discovery first. Map all reference panels, actual routes, templates, permissions, data/actions and responsive states. Preserve current working behavior, authored learning content, protected Python lesson composition, existing design tokens and current uncommitted changes. Report conflicts, capability gaps, pending tasks and the smallest compatible corrections. Do not redesign globally, create duplicate components, add new features, change production data, run migrations, expose secrets, move/delete files, merge or deploy without explicit authorization. Only after approval, implement scoped fixes and verify actual desktop/mobile UI, functionality, security and accessibility. Record per-panel evidence and current test results. Treat future module layouts as proposed, not permission to implement them.

## 20. Official verification references

These links are pointers for the later implementation and compliance review, not claims of current certification or independently refreshed policy research in this document.

- [W3C WCAG 2.2](https://www.w3.org/TR/WCAG22/) — accessibility acceptance baseline.
- [WAI-ARIA Authoring Practices](https://www.w3.org/WAI/ARIA/apg/) — appropriate accessible component patterns.
- [OWASP Authorization Cheat Sheet](https://cheatsheetseries.owasp.org/cheatsheets/Authorization_Cheat_Sheet.html) — server-enforced role/object boundaries.
- [Flask web security](https://flask.palletsprojects.com/en/stable/web-security/) — render and request safety; verify installed version.
- [Cloudflare R2 presigned URLs](https://developers.cloudflare.com/r2/api/s3/presigned-urls/) — check authorization before issuing scoped URLs.
- [Core Web Vitals](https://web.dev/articles/vitals) — field performance definitions and measurements.
- [Google Search Central](https://developers.google.com/search/docs) — SEO and migration verification.
- [Google AdSense placement policies](https://support.google.com/adsense/answer/1346295) — placement review before monetization.

## 21. Open decisions and change control

| Decision | Current position |
|---|---|
| Which homepage order is canonical for next release? | Preserve currently approved implementation; latest concept proposal documented in §6. Founder approval required before rearrangement. |
| Exact token values/primary accent? | Use current approved local `DESIGN_SYSTEM.md` and actual styles; reconcile newer blue brand direction with older workspace accent boards. |
| Actual route coverage and whether the redesign is finished? | Unknown until Codex scans the working tree and current screenshots/tests. |
| Unsupported reference controls (OAuth, push, formats, imports, scheduling, rich notes, AI/runner)? | Verify implementation and permissions. Omit or explicitly block when unsupported; new scope needs approval. |
| Current production rights, privacy, timers, metrics and ads status? | Not verified; do not copy image sample values. Preserve existing rules and obtain policy review. |
| Synapse integration approach? | Single-product, same design system, reuse actual Learning Hubs/practice and account infrastructure; exact implementation after audit and phase approval. |

**Final rule:** DocoDive's UI must be recognizable across every surface, usable by keyboard and mobile, faithful to the approved layouts, backed by real authorized data and maintainable by a solo founder. Improve the existing product incrementally; no second redesign, no fake feature, no unsafe backend change and no unverified claim of completeness.

## Advanced engagement screen specifications

**Proposed extensions.** The original boards remain binding for existing elements. Treat new UI states as separate owner-approved compositions. Use existing routes/templates and shared tokens where possible. Each owned screen is private, honors account restriction and uses semantic content order. Prioritize the heading, current status and primary action over decorative displays.

| Surface | Desktop | Tablet and mobile | Data and actions |
| --- | --- | --- | --- |
| U01 account management | Security rail and dedicated deletion screen with short consequences, optional feedback, verification, final review and receipt. One step title, field group and primary action. | Single column from 768 px down, large labels with email/numeric keyboard hints, inline back/cancel and a final review heading. At 320 px keep action error and confirm within scroll, without covering the shared dock. | Routes behind session and current account proof. Show masked address, actual times, expiry/retry, fresh restricted receipt, restoration and per-system cleanup. Reuse committed state and actionable reason copy. |
| U02 secure entry | Existing compact login/registration, native forms, OTP, recovery and trusted origin. Separate the status lookup journey from regular sign-in. | Full available-width form with close/back visible above keyboard. Alert receives focus and keep useful text on retry. | No additional sign-in provider or session behavior in this extension. Status credential is purpose-bound and expires independently. |
| U16 profile and portfolio | Banner/avatar/name/bio, public level/summary when enabled, featured badges, contribution ranking, then **Contributed Books immediately below ranking**, then other public sections. Initial published shelf up to four covers. | Tablet uses three cover cards; 390/320 px use two narrow cards or readable stacked rows. Profile and edit CTAs stay reachable. Owner-only native order buttons and selection count. | Use bounded published-only cards with genuine cover, title, author, category, language and actual available rating/publication date. Link to authorized Details/Preview. View All opens owned/allowed filtered catalogue. Empty portfolio offers owner contribution path; visitors get a neutral state. Disabled sharing removes private sections. |
| U06 ranking and contribution guidance | Compact heading and four named categories. Week/month/year/all-time scope, rubric link, up-to-three podium and semantic ranked table of ≤25. Pinned own position only where eligible. | Category and period native select/chips, compact list for narrow widths, cover/name wraps safely. Same ordering, visible paging and tie labels; avoid a podium taller than first ranking viewport. | Show score unit, data-through timestamp and unknown movement as absent. Offer opt-out with explanatory feedback. No fabricated players, counts or private timestamp. Contribution guidelines link rights, approved source and review. |
| U09 achievements and detail | Main catalogue grid; summary for real earned/available/next and filters for state, category and tier, native search/sort. Detail in labelled dialog or direct link. | Two columns at 390 px only if names fit; one at 320 px or zoom. Detail becomes bounded sheet with named Close, Escape and return focus, full-page native fallback. | Earned, in progress, locked, retired and unavailable states have separate text. Detail includes current rule, threshold, actual progress/remaining where private, award date if verified, source eligibility and enabled next action. Feature up to three with accessible order controls. |
| U10 dashboard | Private overview with My Library shortcuts, level progress, next goal, streak summary, recent awards, current books and contribution status. Separate bounded activity calendar and list. | Card ordering follows remaining actionable work, then summaries. Seven-day/text alternative before month/year selection. Year grid never requires the entire page to scroll horizontally. | Month/year toggle and previous/next with real range and focus. Calendar includes date and activity label. Show neutral data gaps and tracking start. Detailed history, links and streaks remain private. |
| U18–U21 learning and practice | Existing curriculum tracks, lesson workspace and recommendations. Add a submitted/completed marker next to existing navigation and private progress. | Preserve existing approved reading layout and touch navigation. Offline progress labelled “On this device” until verified. | Reuse routes, content and question banks. Start/resume, complete and retry use authorized outcome. No new hosted code or browser-mark awards. |
| U14/U15 notices | Existing inbox, settings, compact previews and direct details. Achievement notice uses matched semantic icon and committed timestamp. | Same scoped tabs, keyboard retry and no added live polling. Show masked/private information only in owned detail. | Mark read, dismiss and opt-in weekly summary through existing preferences and dispatch. Retry retains earlier state and keeps the menu usable. |
| U08/U12 discovery | Add concise earned/available discovery link only when enabled and when it does not displace the library hero or first cards. | Shared dock and safe area remain clear. No autoplay animation or homepage playback. | Use existing contribute and Learning Hub destinations. Show output only when real. |
| A04/A06/A07 integrity | Reuse form and catalogue. Rights/duplicate/eligibility evidence appears scoped in review with status, offered action and reason. | Compact stack, confirmation receives focus and returns to trigger if cancelled. | Submit/approve/reject under existing guards. Publish updates only after commit. Portfolio/score outcome and reason are derived. |
| A13 and Studio management/A15 | Existing sidebar. Bounded queue, filter/status/deadlines, selectable detail with chronological timeline, deliberate confirm, audit, retry and privacy-safe aggregates. Award operations include rule version, status, compact evidence and before/after decision. | Table headers remain associated on tablet, mobile uses list → detail. Actions within each view stay named, focus restored on back and retry independent of paged scroll. | Server denies unapproved roles. Render redacted evidence, stale/conflict state, cleanup confirmation, aggregate suppression and passive status for Support. Sensitive mutations only after approval and exact grant check. |

### Common screen states and interaction rules

- **Loading:** reserve card and artwork dimensions, mark the region busy and keep existing content/focus where safe. Use announced progress for actual long work. Loading and unavailable views never report zero. **Empty:** label the reason (no eligible records, consent off, filtered empty, tracking not started) and offer a real related action. **Error:** show retry at the failed control with input/paging preserved and visible status on commit. **Disabled:** show missing evidence or scope in text with a valid next step; no focus-only tooltips.
- Use visible accessible names for filter/search/calendar navigation. Summary and progress labels use counts or percentage with units. Calendar has semantically labelled dates and categories, distinct neutral “outside history,” “no qualifying activity” and “awaiting validation” states and a text/table toggle. Keyboard moves by date or maintains native tab navigation with a compact date list. Month navigation announces title and has Escape/return where modal.
- Badge/level cards reserve SVG aspect ratio. Status icon, label, contrast and layout are independent of rarity fill. Dialogs keep previously used trigger focus on dismissal and announce success states at the operation. Deletion confirm receives initial focus on Cancel, retains intact form after failure and rejects accidental duplicate submits. Preserve focus visibility at 200%, reduced motion, small viewports and native form links. Use stable query strings for filter/paging without exposing internal tokens or private IDs.
- Mark compact podium and filters as secondary to actual ranks. Responsive cover rows retain metadata and meaningful actions. Use native picture sizes, an eager visible LCP image only when measured, lazy loading for later covers and assets and bounded fetch. Measure loading geometry for sticky/state changes, keyboard overlap and safe areas before approval.
- Future visual verification covers 1440/768/390/320 px in both themes, native Edge 200%, keyboard, focus, contrast, reduced motion, overflow, touch and physical keyboard/screen-reader evidence. Compare original/current/after for represented controls and separately approved target for new panels. Screenshots must contain only authorized fixture data.
