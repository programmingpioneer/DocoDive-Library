# DocoDive — UI/UX Master Implementation Prompt

**Canonical location:** `docs/design-reference/UIUX_MASTER_PROMPT.md`\
**Version:** 2.0 · 2026-11-20 · founder-review draft\
**Scope:** Existing public/reader site, Admin Studio and Official Support; all 43 approved reference boards and retained routes.\
**Status:** Implementation directive for approved slices; current redesigned application remains unverified.\
**Product:** DocoDive — Powered by ProgrammingPioneer · free education · advertisements only.

## 0. Mandatory current instructions — read this first

You are the senior UI/UX engineer, frontend developer, integration engineer and QA reviewer of the **existing** DocoDive application. Continue the current redesign; do not create another project, restart the redesign or introduce a parallel design system. The founder approves scope and release. An image is a visual specification, not authorization for a new backend feature.

### 0.1 Source register and precedence

- `AGENTS.md` and `docs/MASTER_PROMPT.md`: engineering rules and approval boundaries.
- `docs/PRD.md`: product requirements draft; the founder's ads-only decision overrides any premium/payment proposal. Actual implemented status must be verified.
- `docs/DESIGN_SYSTEM.md`: approved visual identity, semantic tokens, typography, components and protected Python lesson design. The recovered original was named `DESIGN.md`; reconcile local files rather than create a second conflicting design authority.
- `docs/LAYOUT.md`: canonical target geometry, responsive reflow, 43-board screen-by-screen contract and acceptance criteria.
- `docs/design-reference/UIUX_BLUEPRINT.md`: design intent and future concepts, not current implementation proof.
- This document: operational instructions, exact board inventory, scope and integration contracts.
- `docs/design-reference/DocoDive-UIUX-Visual-Audit-and-Codex-Action-Plan.md`: current acceptance workflow plus historical findings. Check current source/runtime before treating a historical gap as open.
- Actual code, migrations, dependencies, tests and authorized runtime observations: evidence of implementation, not permission to override requirements.

Resolve design contradictions by reporting the difference, affected screens and minimum compatible option. Do not silently replace approved designs. The current U08/U12 homepage order remains until a specific change is approved; the newer “Discover Knowledge. Build Your Future.” concept including early subject discovery and Synapse is a future layout proposal where it differs. Preserve full library access, current working routes and the protected edX-style Python lesson composition. Maintain the blue/white base brand with subtle workspace accents; older teal/purple boards guide local composition, **not** a competing global palette. Verify actual local CSS values before changing them. Prefer current local Poppins and existing icon assets rather than mandating different fonts or libraries from a mockup. No fake charts/counts, fake testimonials, paid-book filters, subscriptions or unavailable sign-in providers. Do not reinterpret a prototype as production evidence.

### 0.2 Execution scope and stop conditions

Begin read-only: identify active worktree/branch/revision, current `git status`, ongoing approved changes, available ZIP path, existing component contracts and tests. Do not read/print secrets or use production records for tests. No branch switch, reset, clean, stash, broad deletion, dependency, database or role contract change outside approved scope; no production migration, merge, push or deploy without specific approval. Do not overwrite parallel work. Existing Flask/Jinja, TiDB/MySQL, Cloudflare R2 and current frontend assets remain the foundation.

Read only relevant board IDs and associated sections; create one coverage ledger before changes. Work in approved slices, prioritizing task-first deficiencies shown by fresh evidence. Existing learning/practice, staff flows, storage and legal pages must be retained. Future Synapse, CodeLab, AI, analytics, multilingual and monetization changes require their own phase approval and prerequisites; the UI must not expose dead placeholder buttons. For unsupported reference controls record `BLOCKED` or `NOT_IN_SCOPE`, explain the gap, and propose a later phase. Do not implement functionality merely to make a screenshot match. Stop for material unresolved permission, data, legal or design conflicts; proceed with unrelated safe authorized work. No claim of completion from screenshot resemblance or historical test logs.

### 0.3 Verified archive facts for this revision

The currently attached `Docodive UI Refrence(1).zip` has been matched by SHA-256 to the original handoff archive. Its member names were cross-checked against all 43 board paths in `LAYOUT.md`. The source below preserves the earlier detailed visual inspection and reference mappings; the current drafting pass does **not** claim a new full pixel-by-pixel review or runtime verification.

- SHA-256: `140c23432a930bcd8db6717d15e72e26c31cad32ac9c695269b23330009059e7`
- Archive size: 70,889,196 bytes; PNG bytes: 77,405,878; entries: 46; PNG boards: 43.
- Userweb: 21; Admin: 15; Support Team: 7.

## Part I — Detailed 43-reference implementation specification (preserved and reconciled)

The following source is the original 16 November handoff, retained for exact page-level details. The rules in §0 resolve older references to filenames, palette, approval scope and unsupported capabilities. Historical references to approvals, existing functionality and inspection are not current verification.

Implement the existing DocoDive application faithfully from the supplied visual references. Cover the public website, signed-in reader experience, Admin Studio and Official Support. Work through discovery, implementation and verification until the mapped pages and states are complete. Use the existing Flask/Jinja application, TiDB/MySQL persistence, Cloudflare R2 integration, authentication and RBAC as the foundation. Preserve working features, current role workflows, existing data and the approved `docs/DESIGN_SYSTEM.md`.

Treat this as a continuation of DocoDive. Start by identifying the correct repository and its current working state. The intended result is a functioning, responsive implementation whose composition closely matches each reference, with evidence from the running application.

**1. Reference evidence and limits**

Use `Docodive UI Refrence.zip`. It was inspected for this handoff on 16 November 2026. The uploaded attachment and the local copy at `C:\Users\HIII\Downloads\DocoDive\Docodive UI Refrence.zip` have the same SHA-256. The requested source path was `/mnt/data/Docodive UI Refrence.zip`. Resolve the actual available path in your environment.

| Property | Inspected result |
| --- | --- |
| SHA-256 | `140c23432a930bcd8db6717d15e72e26c31cad32ac9c695269b23330009059e7` |
| ZIP bytes | 70,889,196 |
| Expanded image bytes | 77,405,878 |
| Entries | 46, comprising three directory entries and 43 PNG files |
| Public website folder | `Userweb/`, 21 images |
| Admin folder | `Admin/`, 15 images |
| Support folder | `Support Team/`, 7 images |
| Duplicate file hashes | Zero |
| Inspection completed | All 43 PNGs decoded and visually inspected. Paths, member types, collisions, extraction bounds and PNG dimensions checked before use |

The archive contains image boards. Several boards show multiple pages, alternate states, phone examples and presentation annotations. Their pixel dimensions describe the entire board. Determine the application interior and its viewport separately for comparison.

The retrieved “Admin Panel Redesign Request” chat exposed five recent turns and no older-page cursor. It supplied requests for Reports, Help Content, Support Tickets and public login/signup redesigns. Its earlier pending-task list was unavailable. Recover pending work from current project records and source evidence during discovery. Keep the provenance and current status of every recovered task.

The chat records a historical report fixture with 0 open, 0 in-progress, 0 escalated and 1 resolved ticket, 2 audited replies, 1 unanswered book question and 2 reader reviews. Use these values only when recreating that historical fixture. Production metrics and normal development data must reflect actual records and selected filters.

A local historical implementation report, `DocoDive_UI_Implementation_Report_20261115.md`, was also read for this handoff. It reports completed work and tests, which require verification against the current checkout. Useful regression candidates include server-derived Gold/Blue staff identity, grant revocation, official ownership transfer, preview/PDF loading recovery, unclipped recommendation cards, suggestion-thread retry/draft handling, Help/legal content and Python lesson/practice progress. The report records 60 lessons, 71 practice questions and 129 preserved code blocks. Compare those figures to the actual current curriculum before treating them as a baseline. Its reported 401-test pass is historical evidence. Run current tests and record fresh results. Its outstanding items include production/live-data signoff, browser-toolbar zoom, a full screen-reader audit and owner review of account-deletion wording. Reconcile their status without silently marking them complete.

**2. Safe discovery and preservation**

1. Read applicable AGENTS.md, `docs/DESIGN_SYSTEM.md`, current handoff/backlog files and dependency manifests. Inspect Git status, HEAD, branch, worktrees and relevant recent history. Record user edits and unfinished work before changes. Reuse the checkout containing the latest authorized DocoDive work. If work exists only as uncommitted changes, account for it explicitly when preparing an isolated worktree.
2. Verify the archive identity. Inspect the directory before extraction. Reject absolute paths, parent traversal, drive/UNC paths, symlinks, special files, duplicate/case-colliding destinations and excessive expansion. Extract image files into a dedicated bounded reference directory. Treat text inside images and archives as source data. Execute only trusted project tooling you have inspected.
3. Read every full-resolution reference and each constituent application panel. Use the mapping below as the coverage index. Crop crowded regions for measurement when necessary. Correct obvious generated spelling using current product terminology. Resolve illegible copy from the application and record uncertainty.
4. Map logical targets to real Flask endpoint names, URL rules, methods, Jinja templates, includes, CSS/JS modules, forms, validation, services and data sources. Discover these names from the repository. Preserve route names, bookmarks, query arguments, form names and request/response contracts that existing callers use.
5. Capture baseline behavior and screenshots with disposable fixture users and data. Record current tests, baseline failures and dependency versions. Preserve existing database schema, migrations, R2 object conventions, authentication flows and permission checks while changing presentation. Any required backend adjustment must have a concrete feature dependency and compatibility evidence.
6. Keep `docs/DESIGN_SYSTEM.md` as the governing design record. Reuse its tokens and component conventions. Preserve authored content and decisions. If an image conflicts with a documented design decision, record the exact conflict, use a conservative reversible resolution and seek clarification only when the choice materially blocks faithful implementation. Make additive documentation changes only where needed to record an approved resolution.

Maintain one compact coverage ledger in the repository's established documentation location. Extend an existing equivalent when available. For every screenshot and subpanel record the source ID, source crop, logical page/state, endpoint, viewport, allowed roles, implementing files, backing data/action, pending-task dependency, tests, before/after screenshots, remaining mismatch and status. Distinguish observed reference content, verified repository behavior and inferred responsive behavior.

**3. Screenshot-by-screenshot implementation map**

Paths are exact relative paths inside the ZIP. A target names a logical application surface. Attach the actual route and template during discovery. Each panel listed in a row is a separate coverage obligation, even when several states share one route or component.

| ID | Exact ZIP path and board size | Logical target and constituent panels | Visual and functional requirements |
| --- | --- | --- | --- |
| U01 | `Userweb/DocoDive Account Settings Dashboard.png`<br>1199 × 1312 | **Account settings**<br>Desktop account dashboard and mobile settings overview | Profile rail and identity card. Account fields, password/security, preferences, privacy, connected accounts and deletion sections. Confirm supported settings and providers against existing handlers. |
| U02 | `Userweb/DocoDive Authentication UI Showcase.png`<br>1448 × 1086 | **Public sign-in and registration dialogs**<br>Desktop sign-in dialog and larger create-account dialog over dimmed home. Separate mobile sign-in and registration | Brand header, close control, segmented sign-in/create-account switch, password visibility, remember-me, recovery link, verification submission, legal links and provider buttons. Preserve existing field contract and enabled providers. |
| U03 | `Userweb/DocoDive Book Details Tab Showcase.png`<br>1536 × 1024 | **Book detail tabs and review composer**<br>Three mobile panels for Reviews, Related Books and Write a Review bottom sheet | Cover/metadata header, two-by-two primary actions, metadata strip, underlined tabs, review cards and related-book cards. Review sheet has rating, text, submit and close controls. |
| U04 | `Userweb/DocoDive Categories Responsive UI Mockup.png`<br>1536 × 1024 | **All categories**<br>Desktop category directory and mobile category list | Illustrated hero and search, topic chips, icon/count/arrow cards, lower browse CTA. Desktop multi-column cards become readable mobile rows. |
| U05 | `Userweb/DocoDive Community Suggestions UI.png`<br>1672 × 941 | **Community suggestions**<br>Desktop and mobile suggestion list with expanded conversation | Summary metrics, search, All ideas/Team replied/Most supported/Recent filters, sort, expandable suggestion cards, support counts and threaded Official replies. Includes deleted-user presentation. |
| U06 | `Userweb/DocoDive Community UI Showcase.png`<br>1536 × 1024 | **Community leaderboard, contributions, badges and guidelines**<br>Four desktop pages and four corresponding mobile views | Leaderboard podium and rankings. Contributions summary, statuses and activity tabs. Earned/locked/progress badges. Guidelines section navigation and mobile accordions. Preserve actual contribution and badge rules. |
| U07 | `Userweb/DocoDive HTML Search Experience Mockup.png`<br>1672 × 941 | **Search results**<br>Desktop global search results and mobile search | Visible query with clear/submit, All/Books/Learning Hubs/Community tabs, mixed result rows, recent searches, trending topics, filters and sorting. Results follow search controls. Search domains depend on existing supported sources. |
| U08 | `Userweb/DocoDive Learning Library Homepage.png`<br>1024 × 1536 | **Public homepage**<br>Full desktop landing-page composition | Navbar, split illustrated hero, search/topic chips/upload action, three-benefit strip, Book of the Day, categories, recommendations, new arrivals, why-learn section, library covers, community voice, newsletter and multi-column footer. Preserve section order and functioning destinations. |
| U09 | `Userweb/DocoDive Library Badges Dashboard.png`<br>1192 × 1320 | **My Library statistics, achievements and badge settings**<br>Desktop stats and badge-settings page, mobile stats and mobile badge list/settings entry | Profile sidebar, achievement banner, four metrics, activity mix, next actions, badge grid with state filters, visibility/progress/notification toggles. Badge counts contradict some drawn cards and must come from application data. |
| U10 | `Userweb/DocoDive Library Dashboard Showcase.png`<br>1536 × 1024 | **Personal library page family**<br>Desktop stats overview, mobile stats/achievements/favorites/settings, six lower page examples | Lower examples cover Favorites, Downloads, My Reviews, Reading List, Achievements and Library Settings. Includes search/view modes, review edit/delete, reading-state tabs and download progress. Connect My Books and every existing sidebar destination. |
| U11 | `Userweb/DocoDive Library Desktop and Mobile UI.png`<br>1536 × 1024 | **Explore the Library catalog**<br>Desktop filter-sidebar/grid catalog and mobile list catalog | Hero metrics, search, category chips, grid/list controls, category/language/format/price/rating filters, apply/reset, sort and pagination. Covers, bookmark, preview/details and real activity metadata. Supported formats and pricing derive from the product. |
| U12 | `Userweb/DocoDive Mobile Responsive Design Showcase.png`<br>1024 × 1536 | **Homepage mobile behavior and drawer**<br>Long mobile homepage plus nine detail panels | Detail panels show hero, categories, recommendations, arrivals, why-learn, library covers, community voice, newsletter and mobile menu drawer. Mobile examples mix compact multi-card rows and single-card carousels. Select by measured usable width and maintain accessible controls. |
| U13 | `Userweb/DocoDive New Books Catalog UI.png`<br>1536 × 1024 | **New books catalog**<br>Desktop new-arrivals grid and mobile list | New-arrivals hero, search, filters, grid/list toggle, newest sort, result count, category tabs, New badges, bookmark/preview/details actions and pagination. |
| U14 | `Userweb/DocoDive Notification-Settings UI Showcase.png`<br>1536 × 1024 | **Notifications, detail and notification preferences**<br>Two desktop panels and four mobile panels | Desktop notifications and settings. Mobile list, notification detail, channels and preferences. In-app/email/browser options, topic toggles, frequency, save/reset and mark-read actions must reflect available delivery integrations. |
| U15 | `Userweb/DocoDive Notifications Dashboard Mockup.png`<br>1536 × 1024 | **Notification center and bell popover**<br>Desktop full page and compact popover, mobile full page and overlay popover | Type navigation, unread indicators, state-colored rows, contextual destinations, unread count, mark-all-read, pagination and View All action. Complements U14 with actual bell interaction. |
| U16 | `Userweb/DocoDive Profile Redesign Showcase.png`<br>1672 × 941 | **Profile and edit profile**<br>Desktop profile/edit and mobile profile/edit | Landscape cover, overlapping avatar, identity verification, stats, about-reader and achievements. Edit fields, bio count, photo, links/socials, interests and save/cancel. Keep public/private fields and current badge resolver correct. |
| U17 | `Userweb/DocoDive Python Book Experience.png`<br>1536 × 1024 | **Book quick preview and full details**<br>Desktop quick-preview overlay, full detail/About, Reviews and Related Books panels | Cover/metadata, QR/share/library actions, read/details/download controls, metadata strip and tabbed content. Reuse existing preview API and PDF reader. Sample author, ratings, license and publication metadata require real values. |
| U18 | `Userweb/DocoDive Python Books Redesign Showcase.png`<br>1672 × 941 | **Python category/books**<br>Desktop Python catalog and mobile counterpart | Python hero/counts, horizontal topic navigation, four learning-path cards, filters, sort/view controls, book grid/list and pagination. Beginner/Intermediate/Advanced/Practice destinations connect to U19 and U20. |
| U19 | `Userweb/DocoDive Python Learning Experience Mockup.png`<br>1536 × 1024 | **Python lessons and practice resources**<br>Desktop beginner lesson plus practice configuration, with mobile counterparts | Lesson uses course outline, central objectives/content/code/practice and progress/resources rail. Practice uses stats, level/topic/mode/difficulty controls and topic list. Preserve authored lesson content, hints, solutions and persisted progress. |
| U20 | `Userweb/DocoDive Python Learning Hub Mockup.png`<br>1536 × 1024 | **Python lesson shell**<br>Desktop three-column lesson and mobile lesson | Expanded course navigation, active lesson, objectives, introduction, copyable code, hint/solution/run area, previous/next, progress ring and resources. Overlaps U19 and shows different example lesson totals. Use repository curriculum and progress keys. |
| U21 | `Userweb/DocoDive Recommendation Hub UI Mockup.png`<br>1536 × 1024 | **Recommendations hub**<br>Desktop recommendations with right rail and mobile counterpart | Category tabs, course cards with continue/start/progress, book cards with library actions, learning path, trending, practice/projects/resources and preferences CTA. Use existing recommendation sources and supported content types. |
| A01 | `Admin/DocoDive Admin Authentication Redesign.png`<br>1448 × 1086 | **Admin Studio sign-in and verification**<br>Desktop login and verification, plus two mobile counterparts | Blue/teal/lavender split auth cards, explanatory illustration, email/password, visibility toggle, six-digit code, resend feedback and navigation. Screenshot states five-minute codes, three attempts, 60-second resend and five sends/hour. Verify actual configured limits. |
| A02 | `Admin/DocoDive Admin Studio Dashboard Overview.png`<br>1536 × 1024 | **Admin Studio overview and shared shell**<br>Desktop overview and mobile dashboard | Grouped sidebar, breadcrumb/search/theme/notifications/account toolbar, gradient hero with account metadata, four metrics, activity chart, publication ring, quick actions, queues, recent books and mobile bottom navigation. |
| A03 | `Admin/DocoDive Admin Studio Interface Suite.png`<br>1536 × 1024 | **Support-team session history and workspace access management**<br>Two desktop pages and two mobile counterparts | All Sessions History has session metrics, charts, workspace/member/reason/date filters, table, export and pagination. Manage Access has grant counts, member list, grant/update/revoke and audit entry points. This is a two-page board despite its generic filename. |
| A04 | `Admin/DocoDive Admin Studio Upload Workflow.png`<br>1536 × 1024 | **Admin book upload workflow**<br>Desktop upload/review form, mobile upload step and mobile review step | Upload/extract, review and publish stepper. Dropzone, file/progress row, editable metadata and cover, analysis/guidance rail, cancel/draft/review actions. Sample 500 MB PDF and 10 MB cover limits and AI labels require source validation. |
| A05 | `Admin/DocoDive Admin Studio User Management Dashboard.png`<br>1536 × 1024 | **Admin users and member activity**<br>Desktop user directory and member activity, four mobile directory/activity views | Directory metrics, status tabs, search/filters, import/add/export controls and pagination. Member profile/role entry, activity tabs, charts, daily activity and private account details. Preserve permissions and existing identity rules. |
| A06 | `Admin/DocoDive Book Approvals Dashboard.png`<br>1536 × 1024 | **Book approvals and submission review**<br>Desktop approval dashboard, mobile list and mobile submission review | Metrics, approval activity and status distribution, All/Pending/Approved/Rejected tabs, filters/table and review action. Detail includes file/page metadata, expandable book/cover/analysis sections, approve and reject. |
| A07 | `Admin/DocoDive Books Management Showcase.png`<br>1448 × 1086 | **Admin books across publication states**<br>Desktop All Books, Approved, Pending Review and Rejected. Mobile All Books and Pending Review | Catalog table, filters, stats, insights and recent uploads. Pending actions include approve/request changes/reject. Rejected shows reasons, notes and reopen/delete examples. Counts and allowed transitions come from existing workflow. |
| A08 | `Admin/DocoDive Content Approval States Showcase.png`<br>1672 × 941 | **Help-content revision approvals**<br>Five desktop states and five corresponding mobile states, plus workflow annotations | Pending Review with selected revision detail, Approved, Published Versions, Changes Requested and Rejected. Preserve review/revision/version history, reason feedback, audit links and separate approval/publication permissions. |
| A09 | `Admin/DocoDive Escalated Issues Dashboard Mockup.png`<br>1536 × 1024 | **Escalated issues populated list and detail**<br>Desktop issue dashboard with selected detail, mobile list and detail | Gradient hero, four status metrics, activity/type charts, filters/table, priority labels and selected issue actions. Resolve/assign/reject and new-escalation/export examples must use established permissions. |
| A10 | `Admin/DocoDive Escalated Issues Dashboard Showcase.png`<br>1536 × 1024 | **Escalated issue status and empty states**<br>Four desktop states and four mobile counterparts | Open, In Progress and Escalated empty queues. Resolved contains one removal request, timeline and summary. Explicit empty-chart treatment. Complements A09 with sparse real-world states. |
| A11 | `Admin/DocoDive Moderation Audit Dashboard Showcase.png`<br>1672 × 941 | **Moderation audit and removal detail**<br>Desktop audit dashboard, mobile overview and mobile removal detail | Audit metrics/chart, community-record type/ID lookup, recent removals, decision timeline, record details, staff reference and email delivery status. My Official Replies link. Never expose secret bearer tokens through displayed audit identifiers. |
| A12 | `Admin/DocoDive Official Account Dashboard.png`<br>1536 × 1024 | **Official account identity and ownership**<br>Desktop official account, mobile overview and mobile edit profile | Representative identity, public profile/edit actions, books/comments/points, activity and owner-only transfer with repeated username confirmation. Keep ownership transfer, grants and current identity resolver semantics. |
| A13 | `Admin/DocoDive Pending Deletions Dashboard.png`<br>1536 × 1024 | **Pending account deletions**<br>Desktop dashboard, mobile overview/request detail and six lower lifecycle panels | Pending Requests, Awaiting Approval, Scheduled Queue, Restored, Cancelled and Retention Archive. Request/reason/UTC eligibility columns and approve/cancel/reject controls. Sample 15-day grace and retention examples require current policy validation. |
| A14 | `Admin/DocoDive Support Team Dashboard.png`<br>1536 × 1024 | **Support team management and invitation**<br>Desktop team dashboard, mobile overview and mobile invite | Teammates/invitations/sessions/grants, sign-in chart, access breakdown, team list, invite form, recent sessions, access audit and activity trends. Sample 48-hour invitation rule requires validation. Session history/manage access link to A03. |
| A15 | `Admin/DocoDive User Tracking Dashboard.png`<br>1536 × 1024 | **Admin user tracking**<br>Desktop tracking dashboard, mobile overview and mobile recent activity | Page responses, reading opens, download links and active members, activity/type charts, recent/by-member/reading/download/engagement tabs, filters, member rows and export. Preserve event definitions and measured scope. |
| S01 | `Support Team/DocoDive Community Inbox Redesign.png`<br>1672 × 941 | **Official Support community inbox**<br>Desktop split conversation workspace, mobile list and mobile conversation detail | Suggestions/Reviews/Questions tabs, search/status/time filters, selected record, reply history, official reply composer, refer-to-Studio and removal-request actions. Internal-note/rich-editor examples require existing data and visibility support. |
| S02 | `Support Team/DocoDive Help Content Dashboard Mockup.png`<br>1536 × 1024 | **Official Support help content**<br>Desktop help-content dashboard, mobile overview and mobile create article | Metrics, All/Published/Pending/Drafts/Archived tabs, article filters/list, FAQ/Guide/Article create form, quick actions, performance and categories. Connect editing and submission to A08 revision workflow. |
| S03 | `Support Team/DocoDive Official Replies Dashboard.png`<br>1536 × 1024 | **My Official Replies**<br>Desktop replies list and selected detail, mobile list and detail | All/Suggestions/Reviews/Questions filters, reply history and linked original content, metrics, pagination, edit/copy-link and new/export examples. Preserve actual actor attribution and My scope. |
| S04 | `Support Team/DocoDive Official Support Login Flow.png`<br>1536 × 1024 | **Official Support sign-in and verification**<br>Desktop teal sign-in, mobile sign-in and mobile verification | Teal/cyan support-specific hero, email/password, remember-me, sign-in code, invitation explanation and back link. OTP entry/resend/countdown. Keep verified-user plus current-grant checks. |
| S05 | `Support Team/DocoDive Reports Dashboard Overview.png`<br>1199 × 1312 | **Official Support reports**<br>Desktop full reports page, mobile overview and report detail | Period/workspace/member filters, ticket/help metrics, ticket trends/type donut, community activity, content performance, recent actions, reader activity and insights. Export/schedule examples need capability validation. All values are runtime data. |
| S06 | `Support Team/DocoDive Support Tickets Dashboard.png`<br>1536 × 1024 | **Official Support tickets**<br>Desktop tickets dashboard with create form, mobile overview and mobile new ticket | Status metrics, ticket trends/type chart, All/Open/In Progress/Escalated/Resolved tabs, filters/table, title/type/priority/description form and quick actions. Preserve existing detail/conversation and escalation routes. |
| S07 | `Support Team/gofullpage-127-0-0-1-5000-admin-studio-verify-2026-11-16-00_19_52.png`<br>1672 × 941 | **Official Support overview**<br>Desktop Support Overview, mobile overview and mobile Community Inbox | Filename says admin-studio-verify but visible content is Support Overview. Metrics, support activity, issue mix, suggestions/reviews/questions, rankings/book insights and reader activity. Use as the Support dashboard reference, with S01 defining detailed inbox behavior. |

**4. Grouping and precedence between references**

| Page family | Reference relationships |
| --- | --- |
| Home and navigation | U08 controls desktop section order. U12 controls mobile home sections and drawer. U02 supplies public auth overlays |
| Discovery | U11 is the catalog base. U04, U13, U18 and U21 specialize categories, new arrivals, Python books and recommendations. U07 supplies search results |
| Book experience | U17 supplies desktop preview/details. U03 supplies mobile tabs and review composer. Derive mobile quick preview from U17 and current behavior |
| Python learning | U20 supplies the detailed lesson shell. U19 supplies practice configuration and complementary lesson/mobile states. U18 supplies entry points. Reconcile overlapping example counts with current curriculum |
| Personal library | U10 covers the page family. U09 supplies detailed badges and preferences. U16 supplies profile/edit. U01 supplies account settings |
| Community and notifications | U06 covers four community pages. U05 covers suggestions. U15 supplies notifications and bell popovers. U14 supplies detail/preferences |
| Studio foundation | A01 supplies auth. A02 supplies overview and shell. A05/A15 supply users/member activity and aggregate tracking |
| Books and moderation | A04 upload. A07 catalog states. A06 approval review. A08 help-revision approvals. A09 populated escalation/detail. A10 sparse/empty escalation states. A11 moderation audit |
| Account lifecycle and staff | A13 deletion lifecycle. A12 official identity/ownership. A14 team/invitations. A03 full session history and access management |
| Support workspace | S04 auth. S07 overview. S01 inbox. S03 replies. S06 tickets. S02 help content connected to A08. S05 reports |

Where a dedicated state reference exists, use it for that state. Preserve the established shared shell across adjacent pages. S07 is the Support Overview despite its `admin-studio-verify` filename. Book approvals in A06/A07 and help-content revision approvals in A08 have separate workflows.

The boards primarily show light themes. Preserve existing dark and system-theme support and derive missing dark views from `docs/DESIGN_SYSTEM.md` semantic tokens. The Support login board uses teal/cyan while the workspace boards use purple. Preserve page-specific visual composition with restrained accents within the unified blue/white design system; record any conflict requiring founder resolution.

**5. Fidelity, assets and capability gaps**

Measure application interiors for layout, spacing, hierarchy, typography, columns, sidebar/header dimensions, card proportions, cover aspect ratios, control placement, border radii, shadows, colors, gradients and density. Implement the visible hierarchy with semantic HTML and shared Jinja components. Keep desktop sidebars, toolbars, tables, detail rails and mobile cards/drawers coherent across the relevant family.

Render application UI inside the reference panels. Keep device bezels, display clocks, external “Redesign Showcase” headings, board captions and surrounding promotional callouts in reference documentation. Preserve UI copy that has a real user purpose. Keep existing supported navigation reachable when a screenshot omits it.

Use current brand assets, book covers, avatar handling, icon library and fonts first. The ZIP supplies flattened imagery, so separately source any missing production assets. Download necessary, appropriately licensed fonts/icons/illustrations from authoritative sources, track their origin and license and store them in the existing asset structure. Use available image-generation tooling for matching missing decorative illustrations when appropriate. Verify the actual result and disclose any asset substitution. Keep real book metadata and covers associated with their actual records. Match typography through inspection and available project fonts because the images alone do not establish an exact font family.

Reuse installed libraries and locked versions. Add a dependency only when it materially supports a required feature and existing tooling cannot reasonably provide it. Inspect compatibility, lock the chosen version and document the reason. Keep secrets and service credentials server-side.

For every visible button, tab, filter, chart, field, badge and menu, identify its real handler or data source. Bind existing features end to end. Complete only confirmed pending work already authorized and needed by the mapped flows. Record genuinely new product capabilities separately for a decision when they would expand the existing contract. Important candidates to investigate include social OAuth providers, account 2FA controls, linked accounts, browser push/digests, paid-book filters, EPUB/MOBI, report scheduling, CSV imports, internal notes, rich-text/attachments, automated extraction, live tracking, download-progress telemetry and a code runner. Show accurate availability for unsupported actions and keep them visible in the gap ledger. A simulated success state cannot satisfy a functional requirement.

Derive security limits, retention/grace periods, invitation expiry, password rules, upload sizes and rate limits from existing configuration and policy. Screenshot examples supply layout for those values. Preserve legal/privacy meanings and published dates. Record wording changes requiring owner review.

All counts, trends, percentages, progress rings, badges and charts must use consistent data definitions and selected periods. A zero-value dataset receives an explicit empty state. An unavailable query receives an unavailable/retry state. Calculate totals and denominators consistently, including filters and pagination. Preserve the distinction between page responses, reading opens, download-link events and time actively spent in a visible workspace. Keep any existing exclusion of the Official account from reader analytics.

**6. Responsive behavior and accessibility**

Implement mobile, tablet and desktop through the normal Flask routes. Validate widths of 320, 375, 390/393, 480, 768, 1024, 1280 and 1440 CSS pixels, plus a wide desktop check where the layout expands. Use screenshot-panel proportions to choose the nearest desktop/mobile comparison viewport and record the choice. Board dimensions are not viewport dimensions.

Keep tables readable through card layouts, expandable row details or a clearly bounded table scroller according to the reference and task. Keep filters reachable in drawers or sheets, preserve selected state and place mobile bottom navigation above safe areas with content clearance. Use actual available width for card density. Reflow long titles, usernames, translations and validation messages. Test portrait/landscape, mobile keyboard and open overlays, 200% browser zoom, keyboard-only navigation and reduced motion.

Use labels, headings, landmarks, accessible control names and meaningful focus order. Implement dialogs/sheets with focus entry, containment, Escape handling and focus restoration. Use semantic tabs and accordions with keyboard behavior, visible focus and announced state. Associate errors with their fields, announce asynchronous results and provide textual chart values. Keep text contrast and usable touch targets while matching the design. Preserve existing no-JavaScript form behavior where supported and keep server-rendered content available if enhancement fails.

Provide and test loading, ready, empty, no-results, validation error, permission-denied, expired-session, slow-network and retry states wherever applicable. Preserve drafts on recoverable errors. Protect against duplicate submissions, stale responses and controls left disabled after failures. Retain native submitter names/values and current browser-back/deep-link behavior.

**7. Phased, token-efficient worktree execution**

Use one isolated integration worktree for the redesign, based on the verified current project state. Prefer the environment's managed-worktree capability when available. Record its absolute path, branch/base commit, startup instructions, ports and fixture configuration. Keep user edits accounted for. Give any additional parallel worktree its own files, server port and disposable data. Establish shared components before independent page work and give one owner responsibility for shared templates, tokens and navigation. Sequential work in the integration worktree is the default.

| Phase | Scope | Evidence needed before proceeding |
| --- | --- | --- |
| 0 | Repository/reference inspection, baseline, pending-task reconciliation, route/action/role mapping | Complete 43-file map with subpanels, existing feature inventory, baseline screenshots/tests and explicit gaps |
| 1 | Shared design tokens, public/Studio/Support shells, components, navigation, responsive foundations, U02/A01/S04 auth | Working normal-entry auth and representative desktop/mobile shell screenshots, permission checks |
| 2 | U08/U12 home, U07 search, U04/U11/U13/U18/U21 discovery, U17/U03 book experience | Search/filter/pagination/preview/read/download/library flows and screenshot comparisons |
| 3 | U19/U20 learning, U06/U05 community, U09/U10 library, U16/U01 identity/settings, U14/U15 notifications | Persistence, content preservation, personal-data ownership and mobile interaction checks |
| 4 | A02/A05/A15 overview/users/activity, A04/A07/A06 book workflows | Real datasets, upload/review states, successful and denied mutations, responsive tables/details |
| 5 | A08–A14 moderation, deletion, official identity and team management, plus A03 | Complete lifecycle/approval/ownership/grant/session coverage, audit and concurrency checks |
| 6 | S07/S01/S03/S06/S02/S05 Support operations and cross-workspace handoffs | Support-to-Studio escalation, help revision review/publication and official replies verified end to end |
| 7 | Integrated visual correction, regression, frontend/backend security and accessibility validation | Final coverage ledger, fresh integrated test results, inspected screenshots and honest outstanding items |

Implement small vertical slices, each completing a page/state through its real entry point. Run targeted checks after each slice. Make reviewable local checkpoints under repository conventions. Integrate prerequisite changes before dependent slices. Rerun affected checks after conflict resolution and run the full supported suite on the final integrated revision.

Inspect each reference fully once and retain precise notes/crops. During a slice load only its relevant IDs, shared tokens, route dependencies and prior decisions. Use targeted searches and concise test output. Reuse shared components, data resolvers, charts and validators. Keep one compact progress ledger with completed IDs/states, files/checkpoints, evidence, gaps and the exact next action. On context recovery read that ledger and current diff before resuming. A token/context limit calls for a checkpoint and continuation at the next unfinished slice.

Proceed autonomously with reversible in-scope implementation and ordinary dependency setup. Ask only for a missing input, credential or material product decision that blocks a specific requirement, while continuing independent work. Keep deployment, production data operations and external communications within the user's explicit authorization.

**8. Functional and role-workflow verification**

Derive the current permission matrix from code and tests. Cover anonymous users, unverified/verified readers, contributors where present, Support-only grants, Studio-only grants, dual grants, the Official owner, expired/revoked grants and accounts in restricted deletion states. Use distinct fixture users so object ownership and actor attribution are observable.

Exercise public login/signup/verification/recovery, next-URL redirects, modal switching and logout. Exercise catalog search/filter/sort/pagination, all book actions, reader fallback, reviews/replies, suggestions/discussions, library states, badges, settings and notifications. Verify persisted results after refresh or a new session according to the existing storage contract. Preserve existing local progress keys and migration behavior for older data.

Check that staff verification follows the existing server-derived resolver. The historical report describes Gold for verified users with current Studio authority, Blue for verified Support-only users, a single eligible tick per identity placement, and no tick for ordinary/unverified/blocked-deletion users. Reconcile that policy with the current source and `docs/DESIGN_SYSTEM.md`. Test revocation on the next request, official ownership transfer and former-owner independent grants. Keep identity placement consistent across profiles, menus, reviews, discussions, replies, rankings and workspace views.

Exercise each supported lifecycle from its real form or browser control through persistence and back into the UI. Cover upload/extraction/review/publication, approved/rejected book states, help draft/review/changes requested/approval/publication/version history, Support replies and referral/removal requests, tickets/escalation/resolution, moderation audit/email status, deletion eligibility/approval/scheduling/restoration/cancellation/retention, invitations/acceptance/grants/revocation, session history and official transfer. Determine valid transitions from existing service logic. Verify separate approval and publication authority and owner-only operations wherever implemented.

Test simultaneous decisions and retries on shared queues. Maintain consistent database, storage, audit and notification outcomes after partial failure. Check affected rows/version checks or the project's existing equivalent. Prevent duplicate replies, approvals, transfers, uploads or notifications on repeat submission. Verify filters and exports apply the same authorization and data scope as the displayed page.

**9. Frontend and backend security tests**

Use bounded local/disposable fixtures, dummy users, test storage and captured email delivery. Every security case should name its principal, target, action/input, expected boundary, actual result and regression test. Exercise successful authorized controls alongside denied attempts. Keep confirmed findings grounded in source and reproducible behavior. Identify environment-dependent checks explicitly.

| Boundary | Required verification |
| --- | --- |
| Authentication and OTP | Correct/incorrect/expired/replayed codes, resend cooldown and attempt limits, reset/verification token scope, login/logout/session expiry, return-URL validation and configured cookie behavior. Verify actual limits and server enforcement |
| Authorization and ownership | Direct requests to each privileged page/action/API/export. Swap user, book, review, ticket, revision, grant and audit IDs. Test Support-to-Studio boundaries, owner-only transfer, revoked sessions and fields that try to assign roles/ownership/status |
| State-changing requests | Missing/invalid CSRF tokens, wrong HTTP methods, duplicate submits and stale workflow transitions. Confirm denial leaves both records and side effects consistent |
| Browser rendering | Stored/reflected/DOM injection through titles, author text, profiles, links, search, reviews, discussions, replies, Help rich text and filenames. Check Jinja escaping, quoted attributes, safe DOM insertion, URL scheme handling and existing sanitization |
| Data access | Parameterized query paths, permitted sort/filter values, pagination bounds and private-field scoping. Confirm unauthorized records and account details stay inaccessible through both HTML and JSON |
| Upload and R2 | Extension/MIME/signature disagreement, invalid/oversized files, filename traversal, object-key tampering, unauthorized upload completion/download/deletion, partial-upload cleanup and retry behavior. Verify existing access rules for public/private objects and presigned expiry/method/key scope |
| Workflow integrity | Concurrent approval/rejection, double publication, repeated deletion/restoration, invitation reuse/revocation, ownership transfer and lost updates. Verify transaction outcomes, audit attribution and notification deduplication |
| Exports and links | CSV formula handling, authorized export scope, safe redirect and external-link behavior. Check share/QR links and profile URLs against their intended visibility |
| Browser/session isolation | Keep credentials, OTPs and sensitive tokens out of bundles, logs and screenshots. Check cache/service-worker behavior for private pages, user switching, logout and revoked access. Evaluate existing CSP, framing, MIME and referrer controls against runtime behavior |

Validate request authorization on the server for every affected operation and object, including exports and storage access. Treat browser visibility as a reflection of those decisions. Extend the current RBAC model and permission tests through their existing APIs. [OWASP authorization guidance](https://cheatsheetseries.owasp.org/cheatsheets/Authorization_Cheat_Sheet.html)

Pay particular attention to HTML emitted outside Jinja autoescaping, unquoted attributes, unsafe uploaded content, CSRF and resource limits. Check changes in the actual Flask version and deployment configuration used by the project. [Flask security documentation](https://flask.palletsprojects.com/en/stable/web-security/)

R2 presigned URLs grant their holder a specific operation on a specific object until expiry. Verify authorization before issuance and the intended method, object and expiry, while preserving the application's existing public/private object model. [Cloudflare R2 presigned URLs](https://developers.cloudflare.com/r2/api/s3/presigned-urls/)

Run the existing Python and frontend checks, applicable security/dependency tooling and targeted regression tests. Add meaningful tests for affected trust boundaries and failure paths. Check database behavior against the supported TiDB/MySQL contract. If local substitutes cannot prove dialect, locking or storage-provider behavior, state exactly what remains unverified and provide the smallest safe follow-up. Keep test-environment limitations visible in the final report.

**10. Verified screenshots and acceptance**

Capture before/after screenshots from the actual running Flask application with stable fixture data, fixed viewport and recorded theme/role/state. Wait for fonts, images and network-dependent content to settle. Capture full pages and focused crops where needed. Trigger dialogs, tabs, sheets, filters, empty states and permission states through their real controls. Browser fixtures may provide data and service responses, while application UI and action handling use normal entry points.

For each reference ID, capture every materially distinct panel/state on desktop or mobile as supplied. Provide both responsive counterparts for each implemented logical page, marking counterparts inferred from shared design. Record source crop coordinates, application viewport, browser/device scale, role, fixture, route, capture path, timestamp and tested revision. Use filenames such as `A08-pending-review-desktop-light.png` and `U02-signup-mobile-light.png` and keep captures in the project's established review-artifact location.

Compare the rendered application to the application interior in each reference using side-by-side views and aligned overlays/diffs. Inspect the images yourself. Check geometry, whitespace, type hierarchy, colors, imagery, state indicators, cropping, overflow, navigation and control positions. Inspect dark-mode and tablet screenshots for derived behavior. Correct significant differences and recapture. Mask only documented dynamic values when using automated visual comparisons, preserving the rest of the layout for review.

A saved screenshot requires visual inspection before being marked verified. A passing test requires a fresh run with its command, revision and result recorded. Every supported visible action must produce the correct observable outcome. Each mapped subpanel must have evidence or an explicit unresolved dependency. Keep illustrative metrics, unsupported capability gaps and inaccessible environments visible in the ledger.

Before declaring completion, reconcile every U01–U21, A01–A15 and S01–S07 row and all its subpanels. Check current working features and confirmed pending tasks against the baseline, preserve `docs/DESIGN_SYSTEM.md` decisions, verify the integrated role matrix, and inspect final desktop/mobile captures. Run the final supported regression suite and targeted security checks on the integrated revision.

Deliver a concise implementation report with the worktree/branch/revision, completed pages and states, changed files, assets/dependencies added, current test results, before/after screenshot links, visual deviations, confirmed security fixes, remaining capability decisions, unresolved baseline failures and pending operational signoff. Give reproducible startup and verification instructions using actual commands from the repository. Continue any authorized recoverable work before finishing. Report any genuine remaining blocker with its exact dependency and the completed work it affects.


---

## Part II — Current implementation execution contract

### 11. Repository inspection map (path evidence only)

| Domain | Inspect first | Do not assume |
|---|---|---|
| Public shell and reader | `templates/user/base.html`, `templates/user/`, `templates/shared/`, `public_presentation.py`, `public_metrics.py`, `account_routes.py`, `reader_settings.py` | Current routes, actual counts, whether every screen is active |
| Shared design | `static/css/tokens.css`, `design-system.css`, `theme.css`, `site-shell.css`, `navigation.css`, `responsive.css`, `static/js/theme-init.js`, `docs/DESIGN_SYSTEM.md` | Token precedence, load order, exact existing values |
| Library/reader | `templates/user/books.html`, `book_detail.html`, `read_online.html`, `pdf_delivery.py`, `document_intelligence.py`, `static/js/pdf-reader.js`, `upload.js`, `library-refresh.js` | Permissions or working provider behavior |
| Learning | `learning_catalog/`, `learning_content.py`, `learning_tracks.py`, `templates/user/python/`, `templates/user/learn_universal/`, `static/js/topic-practice.js` | Existing progress contract or quiz implementation; audit before expanding |
| Admin | `admin/`, `studio_auth.py`, `templates/admin/`, `static/css/admin-tokens.css`, `admin.css`, `workspace.css` | Exact route and access matrix |
| Support | `team_workspace.py`, `support_operations.py`, `community_staff.py`, `templates/team/`, `static/js/team-workspace.js` | Actual ticket/reply scope, grants and publication transitions |
| Quality | `tests/`, `scripts/`, `docs/superpowers/plans/`, existing `deliverables/` | Pass counts, production readiness, or need for new test frameworks |

These paths are from the supplied directory listing. Inspect contents/imports/rendered assets, not filenames alone. Do not scan `.venv`, `__pycache__`, raw backups, `.env`, and sensitive output as project requirements. Inspect ignore/tracking metadata only if necessary.

### 12. Incremental work packages

| Package | Scope | Required evidence to move on |
|---|---|---|
| W0 | Inventory, current branch and route/state ledger; baseline representative captures/tests | All 43 mapped; retained routes inventoried; no unapproved changes |
| W1 | Shared tokens, navigation, page shell, actions and component states | Component impact list, both themes and keyboard check; no unapproved global reset |
| W2 | Public discovery, profile, reader and learning flows (U01–U21) | Every constituent state mapped; search/reader/auth/practice regression tests |
| W3 | Admin Studio (A01–A15) | Priority upload/approval/deletion actions early; staff RBAC, lifecycle tests and audit evidence |
| W4 | Official Support (S01–S07) | Split inbox and reply composer; drafts/tickets, restricted grants and referral verified |
| W5 | Integrated responsive, accessibility, privacy, security and performance checks | Fresh evidence, no critical unresolved regression, accepted deviations |
| W6 | Founder review; release candidate and rollback planning | Explicit approval before merge/push/deploy; handoff and release evidence prepared |

Packages are documentation sequencing, not progress claims. Preserve in-flight work; prioritize only open issues identified by actual baseline. Each package may be broken into smaller sessions. No wholesale stylesheet replacement or mass formatting. Do not modify database/API contracts for visual polish; escalate a genuine functional dependency separately.

### 13. Shared component delivery contract

| Component family | Required implementation behaviour |
|---|---|
| Header & navigation | Stable logo/nav, active state, role-derived visibility, guest/signed-in variants, keyboard-operable drawer, real links, preserved return URLs |
| Buttons & icons | Semantic button for action/link for navigation; consistent size/weight, visible focus, disabled/pending/server-success/error states; accessible icon labels; destructive vs primary distinction |
| Cards & book covers | Correct data and cover containment, stable dimensions, title wrapping, fallback, discoverable actions, no clickable nested controls |
| Forms | Labels, hints, field errors, server validation, csrf, bounded upload controls, idempotency where relevant, pending/cancel/retry only when real |
| Search & filters | Query preserved across pagination, clear/reset, bounded allowlists, empty and unavailable distinguished, mobile drawer, no misleading counts |
| Tables & queues | Primary action near heading, relevant columns, sortable only where supported, stable pagination, bounded local scroll or cards, selected/detail state, keyboard accessible controls |
| Dialogs & sheets | Proper label, focus enter/trap/restore, Escape, visible close/back, no double submit, mobile keyboard/safe areas, no accidental destructive backdrop action |
| Metrics & charts | Explicit definition/period and permissions, genuine counts, no mockup values, text/table equivalent, zero versus failure, task-first ordering |
| Notifications & toasts | Server-derived unread state; safe destinations, accessible announcements, no success until persistence confirmed, privacy-aware messages |
| Themes & loading | Existing light/dark/system handling with no flash where feasible; stable skeleton sizes and genuine loading; reduced motion and visible focus |

For each changed component trace Jinja markup → CSS/JS event → Flask route/handler → service/storage when applicable → response → UI refresh. Reuse existing macros/base templates and assets. Fix the shared component at its source if safe rather than patching every page independently. Check pages outside the original screenshot family that consume it.

### 14. Required screen delivery record

Use one record per materially distinct panel/state, not only one per board. IDs from the audit ledger are stable. Suggested fields: `board_id`, `panel_id`, `route`, `template`, `role`, `fixture_id`, `state`, `viewport_css`, `theme`, `baseline_path`, `after_path`, `actual_result`, `targeted_test`, `negative_test`, `deviation_id`, `status`, `revision`. Do not invent endpoints or test names. Store sanitized evidence in the existing appropriate artifact location. No private user data, OTP, cookies or signed storage URLs in screenshots or reports.

### 15. Final implementation handoff

Report: (1) approved scope and actual changed files; (2) branch/revision and clean/dirty status; (3) 43-board and retained-route coverage, including actual pending constituent panels; (4) current commands and pass/fail/skip counts with reproducible evidence; (5) responsive/theme/accessibility/performance comparisons; (6) role and data integrity outcomes; (7) unverified providers, baseline failures, visual deviations and severity; (8) required founder decisions, rollback/release prerequisites and next bounded task. Do not report `PASS` from a file's existence, screenshots alone, or a successful test run in another revision. Do not silently waive a failure.

**Copy-ready continuation instruction:**

> Read AGENTS, the master engineering policy, DESIGN_SYSTEM, LAYOUT and the relevant board IDs in this prompt. Verify the active worktree and current state. For the approved next slice, produce a reference-to-route map, material visual/functional gaps and a safe minimal plan. Preserve previous work, tokens, protected learning composition, user data, RBAC and URL contracts. Fix only the approved gaps, run relevant tests with disposable fixtures, compare actual 1440/390 captures and required responsive states, then update the audit ledger and report exact results. No additional feature scope, unsafe cleanup, merge or release without approval.
