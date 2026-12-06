# DocoDive — Accessibility, Inclusive Learning & Conformance Policy

**Version:** 1.0 · **Date:** 2026-11-20 (Pakistan local date) · **Status:** Founder-review draft\
**Canonical destination:** `docs/ACCESSIBILITY.md`\
**Product:** DocoDive — Powered by ProgrammingPioneer\
**Owner:** Founder; implementation and evidence maintained by the responsible engineering team/agent.\
**Standard:** W3C Web Content Accessibility Guidelines (WCAG) 2.2, Level AA (including Level A).\
**Scope:** Public/guest website, account and reader workflows, PDF viewer and educational content, Learning Hubs and practice, community, Admin Studio, Official Support, transactional communication, consent and advertisements, and approved future modules.

> **Mandatory distinction:** This is an engineering requirements and verification policy, not an accessibility audit result, legal opinion or certification. Existing repository paths, designs and test filenames establish inspection targets only. No running DocoDive application, assistive technology session, actual PDF corpus or production configuration was tested in preparing this document. All unverified acceptance checks begin as `NOT_RUN`. The approved redesign is not complete merely because a reference image exists.

## 1. Purpose, authority and non-negotiable commitments

DocoDive's mission is free, useful education for students worldwide. A learner must be able to discover resources, read, practice, manage their account and obtain support regardless of disability or interaction method. Accessibility is part of product correctness, not a decorative enhancement or a separate paid service.

- Keep educational access **100% free**, with advertisement-only revenue. An accommodation, alternative format, accessible support channel or assistive technology must never require a subscription, fee, ad click or disclosure of a medical condition.
- Preserve the existing Flask/Jinja, HTML, CSS, JavaScript, TiDB/MySQL, Cloudflare R2 and approved integrations. Verify implementation before introducing another framework, component library, accessibility dependency or translation system. Do not replace a working accessible native control to match a static mockup.
- Respect the approved unified blue/white visual direction, light/dark theme, 43 reference boards, protected Python course shell and role boundaries. Make essential accessibility corrections within those constraints. If a visual instruction prevents accessibility, explain the conflict and propose the smallest compatible correction; do not knowingly ship a blocker to match an image.
- Accessibility cannot weaken authorization, anti-CSRF defenses, rights restrictions, account recovery, privacy, moderation, or safe upload handling. Offer an equally accessible secure process instead of granting a bypass. Accessibility information and accommodation preferences are not evidence of identity or permission.
- Never require assistive technology detection, disclose disability status, use invasive tracking, or infer medical conditions from interaction patterns. Use optional, purpose-limited settings only if genuinely needed and approved.
- Deliver real content, real feedback, working controls and real data. Do not claim an accessibility score, compliant document, working read-aloud function or translated page without direct evidence.

### 1.1 Document relationships

| Source | Responsibility / usage |
|---|---|
| `AGENTS.md`, `docs/MASTER_PROMPT.md` | Authority, safe scope, engineering and release rules; read first. |
| `docs/PRD.md` | Product requirements; inherited research draft requires reconciliation; do not adopt premium-service conflicts. |
| `docs/PHASES.md` | Week-one gates and phase sequencing; accessibility from phase 01, not deferred until phase 20. |
| `docs/DESIGN_SYSTEM.md`, `docs/LAYOUT.md` | Tokens, visual patterns, layout geometry and reference mapping; contrast must be measured. |
| `docs/design-reference/UIUX_BLUEPRINT.md`, `UIUX_MASTER_PROMPT.md` and visual audit/action plan | Design intention, board-to-page obligations and evidence ledger. Historical findings are not proof of current defects. |
| `SECURITY.md`, `docs/RBAC.md`, `docs/PRIVACY_COMPLIANCE.md` | Identity, least privilege, data protection, incident/complaint handling; verify approved/current content. |
| `docs/CONTENT_POLICY.md`, `docs/BUSINESS_MODEL.md` | Accessible, licensed educational content; advertising eligibility and protected ad-free surfaces. |
| `docs/CODING_STANDARDS.md`, `docs/TESTING.md`, `docs/SEO.md` | Code conventions, regression suite, accessible semantic HTML and discoverability. |

Follow the authority hierarchy in `AGENTS.md` and the master policy. Applicable legal and security requirements remain mandatory. The active repository, its configuration, approved fixtures and actual runtime evidence establish current implementation facts. Empty Markdown placeholders do not create requirements. Log conflicts, owner decisions and test evidence; do not silently override the source of truth.

## 2. Users, barriers and required equivalent outcomes

| Learner or staff need | Typical barrier | Required design response |
|---|---|---|
| Blind or low vision | Canvas-only PDF pages, unlabeled icons, tiny metadata, lost focus | Accessible names, semantic reading order, usable text/format alternatives, keyboard and screen reader checks, zoom. |
| Color vision differences | Status conveyed by red/green dots, chart color alone | Text labels, distinct markers/patterns, measured contrast, exact-value table. |
| Deaf or hard of hearing | Audio lesson, notification or instructions with no text | Captions/transcripts where applicable, visible status, equivalent input/output. |
| Limited dexterity or mobility | Drag-only upload, hover menu, small actions, rapid clicking | Native keyboard and pointer actions, single-pointer alternatives, large targets, cancellation, adjustable time. |
| Cognitive, learning or language needs | Dense instructions, surprise context changes, memory tests | Clear language, predictable navigation, meaningful errors, visible labels, help, no unnecessary recall. |
| Photosensitivity / vestibular needs | Flashing elements, autoplay, animated counters, parallax | No harmful flashing; pause controls; reduced motion. |
| Temporary or situational limitations | Broken mouse, noisy room, mobile glare, slow data | Core flows through keyboard/touch/text, resilient loading and clear failure recovery. |
| Staff with disabilities | Inaccessible data grids, reply editors or destructive confirmations | Equivalent permitted workflows, accessible charts/forms, no bypass of security or role constraints. |

Use a respectful, plain-language approach. Do not assume a particular disability, expertise, device, nationality or literacy level. Test with disabled users where feasible, through consensual, compensated research if approved. Do not substitute simulated limitations or an automated score for lived experience.

## 3. Normative target and interpretation

WCAG 2.2 AA is the DocoDive design and release target. Meet all applicable A and AA success criteria across the complete page and complete user process, including dynamic states and third-party content that affects the experience. The four principles are **Perceivable, Operable, Understandable and Robust (POUR)**. Use accessibility-supported technologies; native HTML is the default. WAI-ARIA Authoring Practices Guide (APG) is implementation guidance, not a standalone conformance standard. The full WCAG text, criterion definitions, exceptions and conformance requirements govern; this policy is an implementation interpretation, not an abridged replacement.

The following project preferences are intentionally stronger or more specific than WCAG AA in some cases: visible 2px or stronger focus indicator as a design baseline (measured against surrounding colors), 44×44 CSS-pixel comfortable hit areas, no automatically rotating carousels by default, reduced motion, manual assistive technology coverage, and no ads in protected flows. A 44×44 target is not universally mandatory under WCAG AA; the normative 2.5.8 minimum is 24×24 with defined exceptions including spacing. Use the stronger internal baseline unless a justified dense-control exception is recorded.

Do not label the entire platform conformant if an in-scope page/process has an unresolved A/AA failure. A browser tool score of 100, acceptance of a mockup, or a passing unit test cannot establish conformance. Record scoped evidence, not blanket claims. Applicable local/international law and procurement obligations require jurisdiction-specific legal assessment; WCAG is a technical standard and not itself a guarantee of legal compliance.

### 3.1 WCAG coverage matrix (Level A and AA)

Use this register during audits; consult the normative text for exceptions and exact obligations. `NA` requires a documented reason tied to the tested page/process, e.g. no live audio/video, not simply lack of implementation effort. Every row starts unverified. 4.1.1 Parsing was removed in WCAG 2.2; valid, robust HTML remains an engineering requirement.

| Criterion | Level | DocoDive verification focus |
|---|---|---|
| 1.1.1 Non-text Content | A | Meaningful cover, diagram, chart and control alternatives; decorative images ignored appropriately. |
| 1.2.1 Audio-only and Video-only (Prerecorded) | A | Equivalent alternatives for applicable single-media lessons. |
| 1.2.2 Captions (Prerecorded) | A | Accurate synchronized captions for applicable prerecorded media. |
| 1.2.3 Audio Description or Media Alternative (Prerecorded) | A | Visual-only instructional information made available through the applicable alternative. |
| 1.2.4 Captions (Live) | AA | Applicable live instruction has captions; NA if no such media. |
| 1.2.5 Audio Description (Prerecorded) | AA | Applicable synchronized video has audio description of necessary visual content. |
| 1.3.1 Info and Relationships | A | Landmarks, headings, labels, tables, groups, structure represented programmatically. |
| 1.3.2 Meaningful Sequence | A | DOM, PDF and mobile reading order retains meaning. |
| 1.3.3 Sensory Characteristics | A | Instructions not solely by color, position, shape, size, orientation or sound. |
| 1.3.4 Orientation | AA | No forced portrait/landscape without essential reason. |
| 1.3.5 Identify Input Purpose | AA | Applicable personal-data input purposes exposed using standard autocomplete tokens. |
| 1.4.1 Use of Color | A | Link, validation, status and chart differentiation beyond color. |
| 1.4.2 Audio Control | A | Applicable autoplay audio has pause/stop or independent volume control; prefer user-initiated audio. |
| 1.4.3 Contrast (Minimum) | AA | Normal text 4.5:1, large text 3:1; normative exceptions documented. |
| 1.4.4 Resize Text | AA | 200% text resizing without loss of content or function (applicable exceptions). |
| 1.4.5 Images of Text | AA | Use real text instead of raster text where technology permits; evaluate exceptions. |
| 1.4.10 Reflow | AA | 320 CSS px effective width / 256 CSS px height for horizontal-flow content; only essential two-dimensional exceptions. |
| 1.4.11 Non-text Contrast | AA | Applicable meaningful UI boundaries, states and graphical objects have 3:1 contrast. |
| 1.4.12 Text Spacing | AA | Specified user text-spacing overrides do not clip or break controls/content. |
| 1.4.13 Content on Hover or Focus | AA | Applicable additional content dismissible, hoverable and persistent as required. |
| 2.1.1 Keyboard | A | All applicable functionality through keyboard without specific keystroke timing. |
| 2.1.2 No Keyboard Trap | A | Users can leave controls; modal focus containment has an operable exit. |
| 2.1.4 Character Key Shortcuts | A | Single-character shortcuts can be disabled, remapped or active only on focus as required. |
| 2.2.1 Timing Adjustable | A | Applicable time limits turned off, adjusted or extended, with defined exceptions. |
| 2.2.2 Pause, Stop, Hide | A | Applicable moving, blinking, scrolling and auto-updating content controllable. |
| 2.3.1 Three Flashes or Below Threshold | A | No unsafe flashing; internal policy avoids intentional flashing. |
| 2.4.1 Bypass Blocks | A | Working skip link / alternative bypass for repeated navigation. |
| 2.4.2 Page Titled | A | Unique, meaningful title for pages, account states and workspace views. |
| 2.4.3 Focus Order | A | Sequential focus preserves meaning and operability. |
| 2.4.4 Link Purpose (In Context) | A | Descriptive links with meaningful context; book/action target understandable. |
| 2.4.5 Multiple Ways | AA | Applicable pages located by multiple mechanisms, except process steps/results as specified. |
| 2.4.6 Headings and Labels | AA | Descriptive sections and input purpose. |
| 2.4.7 Focus Visible | AA | Keyboard focus indicator discernible for all applicable controls. |
| 2.4.11 Focus Not Obscured (Minimum) | AA | Focused component not entirely obscured by author-created content; internal aim fully visible. |
| 2.5.1 Pointer Gestures | A | Single-pointer alternative to multipoint/path-based gesture where required. |
| 2.5.2 Pointer Cancellation | A | Avoid activation on pointer-down unless permitted; cancel/undo as applicable. |
| 2.5.3 Label in Name | A | Accessible name includes visible text label. |
| 2.5.4 Motion Actuation | A | UI alternative to device/user motion and mechanism to disable as applicable. |
| 2.5.7 Dragging Movements | AA | Single-pointer non-drag alternative unless essential/exempt. |
| 2.5.8 Target Size (Minimum) | AA | 24×24 CSS px minimum or a valid documented exception (including spacing). |
| 3.1.1 Language of Page | A | Correct page language via `lang`. |
| 3.1.2 Language of Parts | AA | Set language for passages where applicable, with defined exceptions. |
| 3.2.1 On Focus | A | Focus alone does not unexpectedly change context. |
| 3.2.2 On Input | A | Input changes do not unexpectedly change context without advance notice. |
| 3.2.3 Consistent Navigation | AA | Repeated navigation appears in consistent relative order. |
| 3.2.4 Consistent Identification | AA | Same function named/identified consistently. |
| 3.2.6 Consistent Help | A | Repeated help mechanisms occur in consistent relative order when applicable. |
| 3.3.1 Error Identification | A | Identify erroneous field and describe error in text. |
| 3.3.2 Labels or Instructions | A | Visible, programmatic labels and necessary formatting guidance. |
| 3.3.3 Error Suggestion | AA | Known correction suggestions unless security or purpose would be jeopardized. |
| 3.3.4 Error Prevention (Legal, Financial, Data) | AA | Applicable legal commitments, stored-data changes/deletions and test submissions reversible, checked or confirmed. |
| 3.3.7 Redundant Entry | A | Previously supplied information reused/available in same process unless exception applies. |
| 3.3.8 Accessible Authentication (Minimum) | AA | Avoid cognitive-function test without permissible alternative/assistance or exception. Allow password managers and paste. |
| 4.1.2 Name, Role, Value | A | Accessible name, role, state and value of controls; state changes exposed. |
| 4.1.3 Status Messages | AA | Meaningful non-focus-changing status available to assistive technology via roles/properties. |

## 4. Repository inspection and existing evidence

The founder's tree dated 19 November 2026 and existing documents establish the following inspection anchors. They are not a route map or verified behavior. Resolve the actual worktree/root and source content before modifications. Use targeted inspection, not repeated whole-repository scans; exclude `.venv`, generated reports, backups, private logs and secrets unless necessary and authorized.

| Concern | Existing paths / families to inspect |
|---|---|
| Shared document, nav and responsive components | `templates/shared/`, `templates/user/`, `templates/admin/`, `templates/team/`; find actual base/include blocks. |
| Semantic tokens/theme and layout | `static/css/tokens.css`, `admin-tokens.css`, `design-system.css`, `theme.css`, `theme-switch.css`, `site-shell.css`, `navigation.css`, `responsive.css`, `workspace.css`, `ui-refinements.css`. Verify cascade and actual asset loading. |
| Interactive state | `static/js/`, notably `theme-init.js`, `pdf-reader.js`, `practice-activity.js`, `topic-practice.js`, `learning.js`, `python-learning.js`, `team-workspace.js`, `studio-auth.js`, `studio-upload.js`. Verify actual initialization. |
| Reader and account | `app.py`, `account_routes.py`, `account_lifecycle.py`, `reader_settings.py`, `reader_signup.py`, `templates/user/`. |
| PDF / uploads | `pdf_delivery.py`, `document_intelligence.py`, `templates/user/`, `static/js/pdf-reader.js`; confirm authorized storage delivery and text layer support. |
| Learning / quiz | `learning_catalog/`, `learning_content.py`, `learning_tracks.py`, subject template families and existing practice engine; do not duplicate. |
| Admin / support | `admin/`, `studio_auth.py`, `team_workspace.py`, `support_operations.py`, `templates/admin/`, `templates/team/`. |
| Consent, caching and communication | `static/sw.js`, `email_design.py`, `notification_text.py`, existing privacy/cookie/help/accessibility templates; verify no private state leak. |
| Verification | `tests/test_design_tokens.py`, `test_reader_navigation.py`, `test_reader_page_controls.py`, `test_reader_auth_controls.py`, `test_home_auth_polish.py`, `test_pdf_reader_controls.py`, `test_topic_practice_engine.py`, `test_practice_engines.py`, `test_cookie_controls.py`, `test_public_legal.py`, `test_team_workspace.py`, `test_support_operations.py`, `test_email_design.py`; `scripts/appearance_audit.py`, `scripts/local_route_audit.py`, design preview scripts. Test filenames do not prove coverage or success. |

The ZIP reference boards guide appearance and layout, not accessible semantics. Screenshots cannot prove interaction order, keyboard access, accessible names, focus visibility during overlays, or conformance. Build directly upon the existing UI rather than creating duplicate accessible pages by default. A conforming alternate version, if truly necessary, needs equivalent current information/functionality, appropriate navigation and conformance review.

## 5. Global layout, semantics and accessible navigation

### 5.1 Document structure

- Every HTML document has the correct language (`lang="en"` initially), meaningful title, one clearly identified main region, a meaningful page heading and hierarchical subheadings. Use legitimate repeated region labels and semantic elements (`header`, `nav`, `main`, `aside`, `footer`, `section`, lists and tables) as appropriate. Do not turn every element into a landmark or add redundant ARIA roles.
- Provide a first keyboard-accessible skip-to-main link. Its activation moves reading/focus context to the real main content; verify across browsers. Repeated navigation must not force users to tab through dozens of controls on every page.
- Use links for navigation and buttons for actions. Do not use clickable `div`, `span` or image-only links when a real button/link fits. Specify `type="button"` for non-submit buttons within forms.
- Set names of repeated controls in context, e.g. “Save Clean Code” rather than ten unrelated “Save” buttons. Include actual visible labels in their accessible names. Hide genuinely decorative icons with `aria-hidden="true"`; use empty `alt` for decorative images not adding information. Do not hide focusable controls or useful content from assistive technology.
- Mark current navigation items using appropriate `aria-current`; use `aria-expanded`, `aria-controls`, `aria-pressed` or native semantics only when matching the actual state. Announce route and meaningful async updates without disruptive focus movement.
- Keep navigation order and labels consistent across the three workspaces; staff navigation includes only permitted destinations, with server-side enforcement independent of visibility.

### 5.2 Responsive DOM order and content visibility

Follow `LAYOUT.md` and its existing CSS-pixel viewport matrix (320, 375, 390/393, 480, 768, 1024, 1280, 1440, and 1920/3840 for relevant wide layouts). Do not infer viewport geometry from image board pixels. CSS layout changes must preserve meaningful DOM/focus order; avoid CSS `order` that misaligns keyboard navigation with visual reading sequence. Mobile and desktop variants must not create duplicated accessible controls or IDs. Use one shared semantic component when possible, or ensure inactive copies are genuinely hidden/unfocusable.

At 200% browser zoom and at 320 CSS px effective width (e.g. 1280 desktop viewport at 400% zoom), core content and functionality remain available without page-level two-dimensional scrolling. Use responsive wrappers for essential wide tables, code blocks, diagrams or document viewing where the two-dimensional presentation really is necessary; do not claim an entire dashboard or form exempt because one table is wide. Test narrow landscape and virtual keyboard height. Keep orientation unrestricted unless genuinely essential. No fixed-height clipping, blanket `overflow-x:hidden` masking, disabling pinch zoom or `user-scalable=no`. Use fluid layout, wrapping, min-width constraints and appropriate container scrolling. Store no preference that unintentionally blocks system zoom.

### 5.3 Focus and interaction geometry

Keyboard focus must be visible in both themes, including on filled buttons, links, controls in drawers, table cells/actions, content on tinted surfaces and dark backgrounds. Never remove outlines without a measured equivalent. Avoid global `outline:none`, negative tab indices on active controls and positive `tabindex` sequencing. Prefer native controls, and APG roving focus only for widgets that genuinely need it. Use `tabindex="-1"` for designated programmatic-focus targets, not as a substitute for proper interactive markup.

Focus targets must not be entirely covered by sticky headers, consent banners, floating ad slots or bottom navigation. Aim for complete visibility, including in narrow/zoomed views. Use appropriate `scroll-padding`/`scroll-margin` or targeted scrolling; do not scroll the page unnecessarily on live updates. Preserve focus when paginating, filtering or updating a form. If a focused item disappears, choose a logical nearby destination or relevant heading and explain the result. Provide usable target geometry: 44×44 CSS px where practical; check the actual hit area rather than the icon graphic size. A smaller target requires criterion 2.5.8 evaluation, spacing and a documented reason; no overlapping hit areas.

### 5.4 Text spacing and scaling

Use existing readable font tokens and scalable units. Permit overrides of at least line height 1.5× font size, following paragraph spacing 2× font size, letter spacing 0.12× font size and word spacing 0.16× font size without lost content or function (WCAG 1.4.12 scope/exceptions apply). Test long titles, names, localization, error messages, 200% resize and browser text scaling. Prefer real text to images of text. Keep metadata readable; low-contrast placeholder text is not a label. Do not hide critical information behind truncation without an accessible way to retrieve it. Use readable measure for learning prose, and internal scroll/copy alternatives for intrinsically long code.

## 6. Design tokens, contrast and themes

Use approved semantic token names after inspecting current CSS. `DESIGN_SYSTEM.md` lists normalized reference proposals, not sampled or verified live colors. Contrast depends on the actual foreground/background pair, opacity, gradient, overlay, anti-aliased edge/outline use, theme, state and surrounding surface. Measure the intended source colors/composited effective colors, not just a screenshot's antialiased text edge pixels. Text on images/gradients must pass at relevant underlying locations. Verify every active control and meaningful icon/state, including hover, focus, selected, error, success, placeholder and links. Inactive component and incidental/logotype exceptions apply only within WCAG definitions; internal goal is readable disabled labels without confusing them with active state.

| Element | Threshold / DocoDive policy |
|---|---|
| Normal text | At least 4.5:1. |
| Large text | At least 3:1 (18 pt / 24 CSS px regular or 14 pt / approximately 18.67 CSS px bold, per WCAG definition). |
| Necessary non-text UI/graphics | At least 3:1 against adjacent colors where required; decorative borders may not be subject to this criterion. |
| Links | Underline or another non-color cue in prose as default; don't rely on hue alone. |
| Focus | Visible, unobscured; strong contrasting outline that is not lost on brand fill, image or dark surface. |
| Status | Visible text + meaningful icon/shape as appropriate; never rely solely on colored dots. |
| Badges | Official blue/gold, verification and status must be identifiable without color; badge is not a permission check. |
| Charts | Distinct series labels/patterns, contrast of required parts, exact text/table data; no hue-only mapping. |

Reference token calculations in Appendix A highlight where the approved palette may need an additional functional token (e.g. a stronger input outline). Do not replace the global brand or arbitrary legacy variables. Inspect cascade and state first, then introduce the smallest compatible semantic correction; maintain design consistency. Test both themes separately, including system preference switch, browser forced-colors/high-contrast mode, dark illustrations, PDF toolbar, code syntax and all focus states. Keep controls understandable when gradients/shadows are absent. Use `currentColor` for decorative icon strokes where appropriate. Do not disable forced colors wholesale. Respect saved user theme and system preference as specified by the existing theme implementation; no forced full-screen flash or theme change during a task.

## 7. Reusable components and dynamic behavior

| Component | Accessible behavior required |
|---|---|
| Navigation drawer / sidebar | Real button toggles, accurate expanded state, accessible label, predictable focus and dismissal. Treat as modal only if background is truly inert; preserve active link. |
| Dialog / sheet / confirmation | Unique accessible name, meaningful initial focus, Tab/Shift+Tab inside true modal, Escape when safe, explicit close, restore focus to invoker or logical successor. Prevent interaction outside modal; do not set aria-modal on nonmodal content. |
| Menu / popover | Use disclosure for ordinary nav links; APG menu only for application-style menus with full keyboard behavior. Escape dismisses, no hover-only access. |
| Tabs | Correct tablist/tab/tabpanel relationships if custom tabs; arrow keys and activation behavior per chosen pattern, linked IDs, focus management. Use links instead when navigating pages. |
| Accordion | Heading containing a real button, expanded state and linked panel; preserve keyboard focus and sensible DOM. |
| Search suggestions | If implementing combobox, follow APG input/listbox pattern and keyboard arrows/Enter/Escape; accessible option names, no overwritten typed text, no unexpected navigation. |
| Carousel | Prefer manual advance; label carousel and controls, announce changes only where helpful, accessible previous/next and touch alternative, no hidden slide focus. If autoplay exists, user-controlled pause and stop as applicable, no time pressure. |
| Book card | Meaningful title link, distinct save/preview/read/download controls, no nested buttons within links, no duplicated accessible actions, fallback for unknown metadata. |
| Filter chips / segmented controls | Native checkboxes/radios or buttons with true state, clear applied filters, labels and reset; don't rely on color alone. |
| Toggle / checkbox | Native controls preferred, visible purpose and checked state, label activates control; confirmation for sensitive changes and accurate persisted result. |
| Tooltip / hover info | Keyboard available, dismissible and hoverable/persistent under 1.4.13 where applicable; critical instructions always visible or accessible independently. |
| Pagination | Navigation landmark, meaningful page labels, current page semantics; preserve readable result summary and a predictable focus destination. |
| Tables | Use real table for tabular data, meaningful caption, proper header cells/scope or associations, row actions named, sort button and `aria-sort` on active sorted header. No role=grid unless full keyboard model necessary. |
| Charts | Accessible summary, exact values table with units and period, labels not color-only; avoid every data point becoming a tab stop, provide keyboard equivalent for tooltip-only values. |
| Drag/drop and reorder | Standard file input/button and explicit move up/down or selection controls; no drag-only workflows. |
| Toast / inline status | Visible and programmatic result, polite announcement for ordinary success/progress; assertive only for urgent errors. Keep message available long enough; durable error/retry option rather than disappearing toast. |
| Loading / skeleton | Accurate real loading indication; decorative skeleton not exposed as content, concise status and busy state where appropriate, handle timeout and error. |
| Empty / unavailable | Clear explanation, actual possible next action, no fake records/metrics. |
| Error/permission page | Meaningful title and heading, generic safe description, usable return/help. Never reveal private data or permit unauthorized retry. |

For async results, use a persistent live region when needed; do not announce every keystroke, progress tick, background event or duplicate visible message. Use debounce/cancel stale requests as appropriate, distinguish failure from empty results, and avoid replacing an entire region when only one item changes. A screen reader must be able to recover from an error independently. For modal behavior, reuse verified existing Bootstrap/Jinja component patterns instead of stacking another global focus trap; test actual implementation and nested overlays. Avoid silently changing contexts on selection; provide explicit submit/apply when context would unexpectedly change.

## 8. Forms, authentication and secure account workflows

Each form uses real labels tied to controls (not placeholder-only), meaningful groups (`fieldset`/`legend`) where appropriate, input types and `autocomplete` tokens matching actual purpose. Mark required fields in visible text and programmatically. Explain constraints before entry and retain safe non-secret values after a recoverable error. Identify field errors by text and `aria-invalid`/associated description; add a linkable error summary for longer forms when useful. Focus summary or first erroneous field according to a consistent pattern after failed submission. Never echo passwords, tokens or sensitive values in messages. Use client validation for usability only; enforce all rules server-side.

- Sign-in, signup, email/OTP verification, forgot/reset password, staff sign-in/verification, invitation and session-expiry workflows must be usable via keyboard and screen reader. Allow browser password managers, autofill and paste. Use `autocomplete="current-password"`, `new-password`, `one-time-code` where appropriate; verify actual supported fields. A segmented OTP UI must accept full pasted values, support backspace/navigation and announce labels coherently; a single input is often simpler.
- Do not require memorization, mental arithmetic, image recognition or other cognitive-function tests for authentication without a WCAG-permitted alternative/assistance or applicable exception. Security requirements still apply. Avoid inaccessible CAPTCHA-only solutions; verify accessible abuse prevention/alternatives without weakening anti-abuse controls. Do not require audio-only alternatives for users who cannot hear.
- Password reveal uses a clearly named button, exposes state without leaking contents, preserves field focus/caret and does not submit the form. Generic server messages should prevent account enumeration while giving users useful next steps.
- Timers require advance warning and an accessible way to adjust/extend where applicable. For security-sensitive expiry, assess the actual WCAG 2.2.1 exception and security policy, not a blanket exemption for all timeouts. Reauthentication should preserve non-sensitive work when safe. Never store protected drafts in insecure client storage solely for accessibility.
- Before destructive account changes, deletion, book removal or submitting graded answers, allow the user to review/correct, confirm or reverse where appropriate under 3.3.4. Provide exact scope, consequences and recovery information; no color-only warning. Server-side confirmation, authorization and concurrency rules remain intact.
- Reuse previously provided information in the same process where allowed; avoid re-entering metadata simply because the form is multi-step. Never auto-populate secrets or bypass identity verification under the redundant-entry criterion.

## 9. Public website, library and learner experience

| Surface | Required accessible outcome |
|---|---|
| Homepage and discovery | Skip nav, meaningful hero heading/search label, visible search results/status, meaningful statistics text, card links and section headings in logical order. Avoid animated counting announcements. |
| Catalog/categories/new/recommendations | Search/filter/sort/pagination work by keyboard; category icons accompanied by real names, counts accurate; result list title and empty status; sensible focus after update. |
| Book detail and quick preview | Title/metadata/license review in proper order, separate actions, keyboard-friendly preview dialog, rating text e.g. “4 of 5 stars” and count, not stars alone. Preserve rights/authorization checks. |
| PDF reader | See section 10; distinguish viewer chrome accessibility and actual document accessibility. |
| My Library/history/favorites | Navigable lists and tabs, textual progress, save/remove state announced, accessible date/empty/confirmation states. |
| Upload/contribution | Standard upload button, file constraints visible, accessible progress/status, useful errors, metadata review and clear copyright/approval state. No drag-only behavior or automatic publication. |
| Account/profile/settings | Labeled profile controls, avatar alternative when informative, editable field errors, theme/preferences accessible; privacy visibility and destructive action explanation. |
| Leaderboards/achievements/community | Rank and badge text, semantic tables/lists, no color/icon-only status, accessible review/report action and moderation feedback. No private activity disclosure. |
| Notifications | Real unread label/state, keyboard bell disclosure, status/timestamp with clear purpose, mark-read and preferences work at narrow width. |
| Help/legal/accessibility | Reachable from repeated help locations, meaningful contact mechanisms, clear accessibility report path, semantic policy text and links. |

Protect the existing learning shell and actual interactions; do not rename established routes or duplicate content to satisfy a visual requirement. Verify the full guest-to-signed-in path, deep links, return navigation and unauthorized states with fixtures. Ensure no accessible label incorrectly promises a capability that does not exist.

## 10. PDF accessibility, document intelligence and alternate formats

A keyboard-accessible toolbar or a text extraction result does **not** make every uploaded PDF accessible. Evaluate viewer UI and document content separately; keep current PDF delivery/auth/storage policy. Content accessibility depends on the source, tags, logical reading order, text, mathematical notation, diagrams, tables and actual rendering/assistive technology support. Do not automatically call a scan accessible because it has an OCR layer.

### 10.1 Viewer requirements

- Expose page title/identity, page count and current page, previous/next controls, labeled page input, zoom in/out/reset or size selection, search if genuinely available, and accessible authorized download/open actions. Provide a keyboard-accessible alternative to pinch and drag/pan. Allow scroll/focus within bounded reader, exit fullscreen/dialog, and return to originating book/detail context.
- If using an embedded frame, give it a meaningful title; if canvas-based, preserve a useful selectable text/document structure where supported rather than canvas only. Verify screen reader reading, search and selection on actual representative documents. Do not claim a browser-native viewer is accessible across every platform.
- Announce page navigation and load/failure meaningfully without reading the entire document on every zoom click. Handle expired signed access, failed storage request, missing file, oversized file or unsupported format with a secure retry/help path. Do not expose storage secrets, private object paths or bearer links in public text/logs.
- For fixed-layout PDFs that intrinsically need two-dimensional viewing, keep the surrounding controls responsive and supply an accessible alternate format where rights and feasibility permit; do not exempt ordinary viewer UI from reflow.
- Reading without visual dependence must be possible for accessible content: no mandatory visual-only page cues, no ad overlay, no inaccessible toolbar gestures. User-initiated read-aloud if supported is optional and cannot replace structured text, braille or screen reader operation. Preserve privacy and avoid sending private text to a third-party speech service without approval.

### 10.2 Content processing and catalog metadata

At intake, distinguish born-digital tagged, born-digital untagged, scanned/image-only, mixed, encrypted/unsupported and unknown documents. Review legitimate content rights before extraction/remediation, derivative formats, OCR or redistribution. Security inspection/quarantine occurs before parsing. Use bounded isolated processing under approved upload policy; no new OCR service or package without explicit scope and cost/security review.

Check text extractability, Unicode mapping, language, heading/tag structure, reading order, meaningful links, tables, figures/alt text, bookmarks where useful, form labels and input order when present. Test with a screen reader and representative real controls. OCR must be checked for accuracy, layout, symbols/equations, multi-column ordering and missing text; OCR is not sufficient by itself. For mathematical materials, preserve formulas, notation and meaningful reading order rather than replacing them with inaccurate text. Do not expose restricted full-text content through accessibility metadata, search indexes or caches.

Proposed catalog status vocabulary (schema changes require separate approval): `NOT_ASSESSED`, `ACCESSIBILITY_REVIEW_REQUIRED`, `PARTIAL_SUPPORT`, `VERIFIED_SCOPE` (with methods and limitations), `ALTERNATE_FORMAT_AVAILABLE`. Keep status explicitly scoped to actual document revision and evaluated capabilities. These are proposed metadata labels, not actual database columns. Prefer human-readable explanations such as “Scanned pages; selectable text has not been verified.” Do not show “WCAG certified” or “fully accessible PDF” absent defensible scoped evaluation. Provide an accessible request/report channel for inaccessible resources, prioritize high-use learning content and offer licensed alternative HTML or other accessible docs where feasible. Never create a paywall or grant unauthorized access as an accommodation.

For new founder-authored material, prefer semantic HTML with accessible downloadable formats; if PDFs are published, author meaningful tags and logical reading order at source, add title/language, appropriate images/table structures and links, then validate. Rights restrictions and inaccessible third-party PDF limitations must be documented and handled honestly; these limitations may prevent whole-site conformance claims. Do not bulk-delete catalog content without owner approval, evidence and policy review.

## 11. Learning Hubs, practice, Synapse and educational media

### 11.1 Existing learning experience

Preserve the protected Python lesson layout and current subject tracks. Course navigation uses semantic headings/lists/links, current lesson indication, progress as meaningful text (not colored bar alone), keyboard reachable outline and mobile drawer. Provide sequential lesson reading order, skip repeated course navigation, clear previous/next, optional accessible table of contents and feedback for loading/empty/error. Code examples are selectable real text in `pre`/`code`, with syntax highlighting that does not convey essential meaning solely by color, copy control labeled and acknowledged, and a keyboard-compatible scroll region where necessary. Do not trap Tab in an editor/viewer. Avoid inaccessible images of source code and provide textual explanations of diagrams.

Use meaningful mathematical notation (e.g. semantic MathML where supported by real target AT/browser) and equivalent accessible representations for formulas, charts and proofs. Validate rather than assume a rendering library is accessible. For statistics charts, expose distribution/units/values, steps and interpretations. Do not reduce mathematical content to meaningless visual alt such as “formula image.”

### 11.2 Practice and Synapse (conditional future integration)

Audit current topic practice and quiz mechanisms before adding Synapse; do not create a second identity, quiz engine or duplicate progress model. A new assessment feature is conditional on roadmap/founder scope and must reuse appropriate verified components. Requirements:

1. Questions have clear instructions and meaningful group labels; radio buttons for single answer, checkboxes for multiple answer, accessible labels/feedback and keyboard-operated answer selection. No color-only correctness or score.
2. Question media and diagrams have equivalent alternatives that preserve the pedagogical task without unintentionally disclosing the answer; if an assessment measures a specifically visual/auditory skill, review what an equivalent accommodation means rather than invent one. Avoid inaccessible or unlicensed question sets.
3. Do not auto-submit merely from selection. Show review, submit, correction or confirmation where appropriate. Announce result, next action and errors once; retain valid answer state securely on failure when possible. Prevent accidental duplicate submits through verified server handling.
4. Default to untimed practice where feasible. For timed assessments, explain timing and provide adjustments/extension/off mechanisms when required, with legitimate essential-time exceptions documented. Accommodation is free and does not require medical disclosure. A countdown should have a visible textual value; avoid announcing every second. Provide accessible warnings at meaningful thresholds. Maintain server-authoritative time/scoring and integrity without blanket exceptions.
5. Show question number/total, answered/unanswered flags and navigation labels, text feedback and accessible results with question-level review where permitted. Keyboard and screen-reader access must work for charts and explanations, not just question selection.
6. Read-aloud, if present, starts/stops by explicit user control; preserve screen reader compatibility and privacy. Do not send question/answer data to external services without approved rights, use and retention controls. No forced autoplay or ads during active assessments.
7. Assess accommodations and score analytics without exposing disability status or publishing unfair comparisons; collect no additional sensitive metadata without a lawful, separately approved reason.

### 11.3 Audio, video and live content

When added, publish accurate captions and transcripts as applicable, including meaningful non-speech sounds, speaker changes and punctuation; provide audio descriptions/alternatives required by WCAG. Avoid auto-generated captions without quality review. Captions should not obscure essential learning content, and player controls must be keyboard/screen-reader accessible (play/pause, seek, volume, captions, speed). For live instruction, plan live captions before enabling it. No autoplay audio by default. Offer non-media equivalent when necessary and preserve licensing. Test with actual media and player; absence of media is `NA` only for relevant criteria, not the entire accessibility program.

### 11.4 Future CodeLab, analytics and AI

CodeLab is conditional future scope, not approved by this policy. Use a keyboard navigable code editor or equally useful plain-text alternative, clearly labeled run/stop controls, accessible terminal output and errors, concise announcements, focus escape, selectable output and safe execution boundaries. Never run untrusted code in the Flask host; accessibility does not waive sandbox/security gate. Analytics charts must expose exact values, range, units, missing-data labels and interpretation without relying on chart color or hover. AI tutoring if approved must have labeled controls, user-initiated streaming/cancel, accessible incremental feedback without flooding live regions, limitations disclosure and non-AI learning alternatives. Do not infer disability from AI prompts or share sensitive learner context without approved controls.

## 12. Admin Studio and Official Support

Staff accessibility is required, not optional simply because a workspace is internal. Keep role permission checks, authentication and audit behavior independent of presentation. Use approved task-first hierarchy (upload, review, reply, ticket) before secondary charts. Administrative actions remain scoped to actually permitted capabilities; an accessible alternative must never create a bypass or leak a confidential record.

| Workspace workflow | Accessibility requirements |
|---|---|
| Overview / analytics | Semantic headings, KPI name/value/timeframe, chart/table equivalents, direct high-value action links and no color-only trend status. |
| Book upload / review / approvals | Accessible step labels and file chooser, progress/error/result, metadata and rights confirmation, preview, change reason and review status. |
| Books/reviews/users removal | Identify target, explain scope and consequences, safe confirmation, proper focus restoration and durable completion/failure feedback. Verify denied path and actual data state. |
| Members/roles/team management | Text labels for roles and grants, table headers, search/filter navigation, accessible invitation/verification, permission warnings and review prior to change. |
| Pending account deletions | Textual workflow status and schedules, accessible date/time semantics, action names tied to target; restoration/cancel only when authorized, confirmed result. |
| User tracking and audit | Labeled filters/periods, table headers, accurate time and event descriptions, accessible pagination and authorized export. No sensitive information exposed through hidden mobile content or aria-label. |
| Escalations / moderation | Queue/list and detail readings in meaningful order, status/reason text, accessible assignment/resolve actions within actual permission model; history available without hover. |
| Support inbox / official replies | Keyboard thread navigation, readable sender/message chronology, labeled composer, send status and retry, accessible quoted content; polite updates not stealing typing focus. |
| Tickets / reports / help content | Accessible create/edit/submit, rich text editor with keyboard access or equivalent supported editor, revision state, textual approval and escalation status. |
| Mobile workspaces | Drawer and list/detail routing preserve focus, main task and back path; tables usable by scroll or equivalent data cards with explicit labels. No desktop-only staff action if permitted and feasible. |

Do not expose admin menu items to support-only/ordinary users as an accessibility fallback. Test both authorized and denied access paths, including direct URLs and server-side handlers. Ensure evidence screenshots and screen-reader logs use synthetic accounts and redacted data, never production ticket content, credentials or private student identifiers.

## 13. Advertising, consent and privacy

All education remains free. Ads-only monetization is subject to `BUSINESS_MODEL.md`, rights review, actual provider approval and policy compliance. Accessibility implementation does not authorize ad activation. No real ad scripts/clicks in QA. Use disabled/stubbed inventory to check slot layout; provider behavior requires a separately authorized review before launch.

Eligible public pages must reserve stable ad geometry, expose a clear visible advertising label, keep ads away from download/read/navigation controls and never make them look like DocoDive buttons. Ensure embeds have an intelligible title where applicable, are not keyboard traps, do not cover content/focus, cannot auto-play disruptive media, and preserve usable access with content blockers or absent inventory. A provider's inaccessible ad creative does not become acceptable solely because it is third-party. Report or restrict problematic inventory and avoid unsupported claims of whole-page conformance. Do not place ads in PDF Reader, active quizzes, CodeLab, authentication, Admin Studio or Official Support per the business policy. Accessibility options, consent controls and reading must not require an ad click.

Consent banner/settings require labeled, equal-quality keyboard and screen-reader paths to accept/reject/manage applicable choices; no inaccessible modal, color-only choice, forced visual challenge or hidden rejection. Ensure focus visibility and non-obstruction at small height. Keep the actual legal consent policy and nonessential-script gating intact. Do not collect disability or assistive technology identifiers as advertising segments. No raw audit logs or user reports sent to unauthorized tracking tools. Review third-party widgets and analytics with security/privacy scope. Necessary accessible support may not require public disclosure of the learner's disability.

## 14. Internationalization, writing and accessibility feedback

English-first remains approved direction. Do not add fake Urdu/Arabic translations, imply all resources are translated, or mandate a translation framework without approval. Plan Unicode throughout; use translatable visible strings and matching accessible labels, not separately drifting copies. Mark individual language passages with `lang` where needed; set page direction for actual RTL content and use logical layout properties. On mixed-script text, verify names, punctuation, numbers, inline code, mathematical symbols, URLs and bidirectional reading order. RTL review includes focus order, drawer placement, arrow icons, dates, filters, table cells and screen reader pronunciation with real translations. Allow long labels to wrap. Date/time output must be readable, localized where supported and consistent with server semantics. Do not infer locale from disability or user identity.

Use plain, specific text: headings explain purpose; labels use the same words for the same actions; errors give safe corrective action. Avoid “click here,” “see green item,” “on the right only,” unexplained acronyms and all-caps instruction text. Alternative text conveys the intended information, not file names or decorative descriptions; when adjacent text conveys exactly the same meaningful information, avoid repetitive announcements. Email templates should include meaningful links, accessible heading order, text alternatives, readable colors, responsive width and a usable text version when supported; do not include secrets or hidden private metadata.

### 14.1 Accessibility statement and user reports

Maintain an honest public accessibility page (inspect existing template/routes first) describing target WCAG version/level, evaluated scope/date, known limitations including third-party PDFs, contact/help route and method for reporting barriers/requesting alternatives. Distinguish target from conformance status. State remediation expectations only when approved and support capacity exists; do not fabricate response guarantees. Make the reporting process accessible and free, without requiring unnecessary account creation or medical proof. Request optional page URL, task, description, browser/AT if the user wishes, preferred contact and safe attachment; warn not to include passwords, student records or other sensitive data. Minimize, restrict and retain reports under privacy policy; use a support/triage route rather than a new public database without approval.

Proposed internal handling: acknowledge via actual support workflow, reproduce with consent/synthetic data, assign severity and owner, offer an accessible temporary workaround/alternative when available, fix with regression test, verify and communicate closure. Track recurring barriers in issue ledger. These are target operational practices, not existing SLA claims.

## 15. Reference-by-reference accessibility verification

This matrix uses the exact board identifiers and titles in the latest `docs/design-reference/DocoDive-UIUX-Visual-Audit-and-Codex-Action-Plan.md`. Consult `LAYOUT.md` and the ZIP inventory for exact image paths, constituent panels, mapped routes and approved visual decisions; do not infer routes from titles. The matrix adds accessibility-specific checks, not a new redesign or a replacement audit. Each reference may represent multiple independent pages, dialogs, mobile states or workflows; test every retained applicable state, not just one board screenshot. All 43 start `NOT_RUN` until evidence exists. Record the real route/template/component, role, viewport, theme, input/AT combination, steps, result and artifact.

| Board | Mapped surface | Mandatory accessibility focus (in addition to all applicable criteria) |
|---|---|---|
| U01 | Account settings | Grouped labels, tab order, error recovery, privacy controls, deletion confirmation. |
| U02 | Public sign-in and registration dialogs | Focus entry/return, keyboard escape, paste/autofill, verification and recoverable validation. |
| U03 | Book detail tabs and review composer | Tabs/links semantics, accessible star rating, field labels, moderation/submit feedback. |
| U04 | All categories | Meaningful category link names, actual counts, search/filter keyboard, narrow reflow. |
| U05 | Community suggestions | Clear suggestion form and terms, labels, character limits, success/error, status text. |
| U06 | Community leaderboard, contributions, badges and guidelines | Rank/table semantics, badge text, headings, focus and privacy-safe links. |
| U07 | Search results | Search label, suggestions pattern, result announcement, filter/reset/pagination, no focus theft. |
| U08 | Public homepage | Skip link, hero/search, card headings, stats text, carousel and CTA controls. |
| U09 | My Library statistics, achievements and badge settings | Chart alternative, progress name/value, meaningful badge settings, keyboard state change. |
| U10 | Personal library page family | Tabs/navigation, status, readable cards, save/remove, empty/error and pagination. |
| U11 | Explore the Library catalog | Card links/actions distinct, search and sort labels, no hover-only controls, reflow. |
| U12 | Homepage mobile behavior and drawer | Accessible drawer, focus return, touch targets, no sticky obstruction or zoom clipping. |
| U13 | New books catalog | Date/readable order, filters, pagination, title/cover alternatives. |
| U14 | Notifications, detail and notification preferences | Text unread status, labeled toggles, timestamp, save/error feedback. |
| U15 | Notification center and bell popover | Meaningful bell name, expanded state, keyboard and dismissal, unread count without noise. |
| U16 | Profile and edit profile | Alt/context, labels and validation, file upload/paste, privacy and save outcome. |
| U17 | Book quick preview and full details | Dialog focus, meaningful metadata, separate preview/read/download, license and accessibility metadata. |
| U18 | Python category/books | Search/filter, meaningful category and resources, no color-only language/level cue. |
| U19 | Python lessons and practice resources | Lesson sequence/code text, progress and quiz controls, readable explanations. |
| U20 | Python lesson shell | Protected outline/lesson layout, current lesson, keyboard drawer, code scroll/copy, no traps. |
| U21 | Recommendations hub | Meaningful personalized sections, clear reason where supported, accessible controls and privacy. |
| A01 | Admin Studio sign-in and verification | Password manager/OTP paste, modal/field focus, accessible error and session expiry. |
| A02 | Admin Studio overview and shared shell | Keyboard sidebar, meaningful KPI/period, chart data table, task-first links. |
| A03 | Support-team session history and workspace access management | Table headers, text session/grant state, confirmation, no unauthorized access. |
| A04 | Admin book upload workflow | Non-drag file choice, step labels, metadata errors, actual progress and rights confirmation. |
| A05 | Admin users and member activity | Table headings/sort, filters, action names, chart alternative and protected details. |
| A06 | Book approvals and submission review | Focus review, metadata/rights and reason text, approval/rejection confirmation, denied state. |
| A07 | Admin books across publication states | Text status, selection/bulk controls, accessible edit/delete with scope and server feedback. |
| A08 | Help-content revision approvals | Reviewable change text, accessible diff/alternative, clear approval state and reason. |
| A09 | Escalated issues populated list and detail | List/detail focus, state and priority text, labeled permitted actions and history. |
| A10 | Escalated issue status and empty states | Meaningful empty/filter/error state, no color-only status, clear navigation. |
| A11 | Moderation audit and removal detail | Accessible actual audit table, target/reason text, permission-safe detail, no hover-only content. |
| A12 | Official account identity and ownership | Badge role text, meaningful profile labels, authorized change/confirmation and focus. |
| A13 | Pending account deletions | Distinct queue/archive states, scope/date/time text, confirmed cancel/restore if permitted. |
| A14 | Support team management and invitation | Invitation field labels, role/grant text, safe change confirmation, readable mobile cards. |
| A15 | Admin user tracking | Range/filter labels, exact data alternative, privacy-safe row details, pagination. |
| S01 | Official Support community inbox | Accessible thread list, keyboard reading and composer, send/retry status, stable focus. |
| S02 | Official Support help content | Heading structure, accessible editing, draft/revision status, submit/approval feedback. |
| S03 | My Official Replies | Meaningful replies, safe navigation, filters, accessible status and privacy. |
| S04 | Official Support sign-in and verification | Accessible authentication and OTP, keyboard and error recovery; no access escalation. |
| S05 | Official Support reports | Labeled report filters, summary/values and data table, authorized export/action. |
| S06 | Official Support tickets | List/detail/create workflow, labels and validation, status text, reply/resolve permissions. |
| S07 | Official Support overview | Real KPI text, chart alternative, keyboard navigation and high-value support actions. |

Beyond boards: inspect the actual route inventory and retain all applicable existing surfaces, including password recovery, PDF reading/downloading, user upload, cookie/consent, help, privacy, terms, accessibility, errors/404/403/500, session expiry and other subject/course variants. Do not declare 43/43 complete when a board's additional states or a route outside the boards remain untested. Use representative shared-component testing plus targeted variations, but a known failure anywhere in release scope must be addressed and disclosed.

## 16. Engineering implementation patterns (illustrative, not direct patches)

Examples show intended semantics. Map to existing template blocks, CSRF binding, CSS tokens, localization and JS lifecycle after inspection. Do not paste a parallel layout, global reset, alternative auth flow, hardcoded API, duplicate component or new dependency. Maintain HTML escaping and server-side authorization. Code snippets have not been executed inside DocoDive.

### 16.1 Shared skip link and real action controls

```html
<a class="skip-link" href="#main-content">Skip to main content</a>
<!-- Existing header and navigation remain here. -->
<main id="main-content" tabindex="-1">
  <h1>Explore the library</h1>
  <!-- Existing page content. -->
</main>
```

```css
/* Map these illustrative colors to verified theme tokens. */
.skip-link {
  position: absolute;
  inset-inline-start: 1rem;
  top: 0;
  transform: translateY(-160%);
  padding: 0.75rem 1rem;
  z-index: 1000; /* coordinate with the existing overlay stack */
  background: #fff;
  color: #101a3c;
}
.skip-link:focus {
  transform: none;
}
:where(a, button, input, select, textarea):focus-visible {
  outline: 2px solid var(--dd-accessible-focus, currentColor);
  outline-offset: 3px;
}
@media (forced-colors: active) {
  :where(a, button, input, select, textarea):focus-visible {
    outline-color: Highlight;
  }
}
```

The outline example is not a global patch recommendation: verify cascade, background contrast, clipped outlines and custom widgets. A selected button with white text may need a dedicated two-tone outline rather than `currentColor`. Verify skip activation sets usable context; add narrowly scoped focus handling only if native behavior is insufficient. Use motion suppression scoped to actual nonessential animation, not a universal CSS override that breaks functional transition-dependent code.

### 16.2 Error association and async status

```html
<label for="book-title">Book title (required)</label>
<input id="book-title" name="title" required
       aria-describedby="title-hint">
<p id="title-hint">Use the title shown in the source document.</p>
<!-- Render an associated error element and aria-invalid="true" only for an invalid field. -->
<p id="upload-status" role="status"></p>
```

On a validation failure, set `aria-invalid="true"` and append the real error element's ID to `aria-describedby` while preserving the hint. For ordinary progress/status use `textContent`, not unsafe `innerHTML`, and update only after verified state changes. For example, `status.textContent = messageFromValidatedResponse;` with non-sensitive text. Never announce success before server confirmation; handle timeout, permission rejection and stale responses. Keep real server CSRF and validation, no example endpoint or credentials.

### 16.3 Status, charts, and accessible data

```html
<!-- Example semantic shape. Bind actual permitted metrics, not mock data. -->
<section aria-labelledby="activity-heading">
  <h2 id="activity-heading">Recent activity</h2>
  <!-- Existing visualization and meaningful text summary. -->
  <table>
    <caption>Activity by date</caption>
    <thead><tr><th scope="col">Date</th><th scope="col">Count</th></tr></thead>
    <tbody><!-- Render authorized, validated actual records. --></tbody>
  </table>
</section>
```

For complex header relationships use explicit associations as needed. The accessible data alternative must match chart time interval, filtering and units; don't hide actual values in `aria-hidden` content when there is no other access. For charts with SVG/canvas, choose an appropriate accessible name/summary and usable data table; ensure decorative chart internals do not create excessive meaningless focus stops. Chart values must not contain private data beyond the viewer's permissions.

## 17. Verification strategy, tooling and supported environments

### 17.1 Baseline before changes

1. Verify active repository/worktree, branch/commit and dirty changes; confirm an isolated development/test environment with synthetic accounts and non-production storage and database. Do not run tests that contact live services or modify production. Existing worktree is not a backup.
2. Inspect all relevant existing tests and commands/dependencies; infer nothing from filenames. Reuse existing testing framework and scripts. Run a narrow baseline and log pre-existing failures separately. Do not install packages or globally change browser/system settings without approval.
3. Build route and state inventory by role, template/base/component and reference ID. Audit shared components first, then each actual process. Record exact source line/function references without secrets. Choose fixtures including empty/error/populated, long strings, slow/failed requests, and authorized/denied states. Explicitly mark features not implemented and dependent future features.
4. Compare actual computed styles, accessibility tree, keyboard, screen-reader output, and screenshots in both themes. Capture repro steps rather than only summary scores. Fix root cause with a scoped patch, add regression, rerun related functional/security tests and manual cases.

### 17.2 Required test techniques

| Method | Purpose / limit |
|---|---|
| Existing Python/route/template tests | Verify emitted semantics (labels, unique IDs, heading/landmark presence, authorization, server errors, no private data in alternate UI); not proof of browser/AT behavior. |
| Existing browser tests, if available | Exercise focus, keyboard, UI states, layouts, async behavior, responsive conditions and regression. Reuse existing driver; do not mandate Playwright/Selenium installation. |
| axe-core, WAVE, or equivalent approved tooling | Find automatable failures in real rendered states. Inspect results, validate false positives, save version and scope. A score or absence of violations is not conformance. Use only approved local tooling or non-sensitive public pages, never submit private staff URLs/data to external scanners. |
| Browser accessibility tree / devtools | Inspect name, role, state, computed semantics and DOM order. |
| Manual keyboard-only | Tab, Shift+Tab, Enter, Space, Escape, arrow keys where applicable; trace full workflows and focus before/after overlays/dynamic updates. |
| Screen reader manual | Verify read/list/forms/navigation modes, headings/landmarks, meaningful names, announcements and recovery in actual task path. |
| Contrast measurement | Effective foreground/background and non-text colors for all themes/states; check gradients, outlines, forced colors. |
| Zoom/reflow/text spacing | Browser 200%, 400% equivalent 320 CSS px, responsive widths, text-spacing overrides, landscape and mobile keyboard. |
| Motion and high contrast | `prefers-reduced-motion`, forced-colors, animation pause, focus visibility, audio controls. |
| Content/PDF review | Tagged, untagged, scanned, math/table examples, actual reading order and alternative format accuracy, rights-bound safe access. |
| User testing | Consensual real user tasks where feasible; record barriers, not medical profiles or unnecessary identity information. |

### 17.3 Browser and assistive technology matrix

Minimum week-one target is representative Windows keyboard and screen reader coverage plus responsive device evidence, expanding cross-platform manual verification before a broad conformance claim. Real mobile assistive technology is not equivalent to browser emulation. Verify actual available browsers, OS and versions. No claim of successful NVDA/VoiceOver/TalkBack testing when those environments are unavailable. An unavailable matrix cell is `BLOCKED` or `NOT_RUN`, not `PASS`.

| Environment | Target checks |
|---|---|
| Windows + Chrome or Edge + NVDA | Major end-to-end reader and staff workflows, focus/labels/announcements. |
| Windows + Firefox + NVDA | Independent browser/AT combination for shared components and key processes. |
| Windows forced colors/high contrast; keyboard only | Focus, meaningful state, icons, forms, tables and navigation. |
| macOS + Safari + VoiceOver | Key public/reader workflows and native controls where device access available. |
| iOS + Safari + VoiceOver | Real touch reading order, rotor/controls, drawer/consent/form/PDF behavior. |
| Android + Chrome + TalkBack | Real touch navigation, labeled actions, form/reader/practice flows. |
| Desktop low vision / browser zoom and text overrides | Reflow, unclipped focus, readable labels, sticky elements, content stability. |
| Touch-only or alternative single-pointer | Drag alternatives, touch targets, cancellation, gestures and orientations. |

In every test record actual device/OS/browser/AT versions, width/height/zoom, input, theme, reduced motion/forced colors setting, route/state, fixture and commit. Capture redacted screenshots as supplement; a screenshot cannot show what is announced by AT. Do not record user audio or personal information without permission. Test effective CSS width rather than device branding. Where resources are limited, prioritize complete core processes instead of arbitrary scanner coverage. Report untested combinations explicitly, and do not make a wider accessibility claim than supported.

## 18. Acceptance tests and traceable release evidence

Use the following stable identifiers alongside existing functional/security tests. All statuses are `NOT_RUN` in this draft. Each test must have reproducible evidence; a unit test, screenshot, or manual test proves only the specific assertion it covers. `PASS` requires evidence; `FAIL`, `BLOCKED`, `NOT_RUN`, and `NA` remain distinct. A known failed applicable A/AA criterion cannot be written off as a design preference. Record scope and reasons for any `NA`.

| ID | Test / method | Acceptance outcome |
|---|---|---|
| A11Y-01 | Navigate each workspace using keyboard from page load | Skip link reaches main, headings/landmarks meaningful, every permitted action reachable. |
| A11Y-02 | Inspect DOM/AT reading order at desktop and mobile | Content and focus sequence logical; no hidden duplicate focus targets/IDs. |
| A11Y-03 | Inspect rendered controls with accessibility tree | Real accessible name, role, value/state; visible label included in name. |
| A11Y-04 | Test theme and navigation focus | Visible focus in both themes; no entirely obscured focus by sticky bars, consent, drawer or overlays. |
| A11Y-05 | Open and dismiss modal with keyboard | Correct initial focus, modal containment, exit, focus restored; no hidden background action. |
| A11Y-06 | Use popovers, tabs, accordion, menus and carousels | Native/APG appropriate keyboard behavior and states; no hover-only or trap. |
| A11Y-07 | Test contrast in rendered content | Applicable normal/large text and graphical/UI contrast pass; evidence by actual pairing and state. |
| A11Y-08 | Test color-independent meaning | Links/status/charts/validation understandable without color; actual values and labels. |
| A11Y-09 | 200% resize and browser zoom | No text/function loss (applicable exceptions documented). |
| A11Y-10 | 320 CSS px effective width / reflow | No unintended two-axis page scrolling, no hidden tasks; necessary two-dimensional regions independently reviewed. |
| A11Y-11 | Override WCAG text spacing | No lost or clipped text, labels, controls or content. |
| A11Y-12 | Orientation and virtual keyboard | Essential actions remain reachable in portrait/landscape and with mobile keyboard. |
| A11Y-13 | Pointer targets and cancellation | Minimum criterion met or justified exception; comfortable internal target sizes, no unintended activation. |
| A11Y-14 | Drag/gesture alternate operation | File chooser and equivalent single-pointer buttons work; no drag/pinch-only requirement. |
| A11Y-15 | Reduced motion, autoplay and flashes | Nonessential motion controlled, no unsafe flashing, applicable pause/stop provided. |
| A11Y-16 | Search autosuggest/filter/sort | Keyboard/result count and failure feedback meaningful; typed text and focus preserved. |
| A11Y-17 | Book action cards and rating | Distinct named actions, no nested controls, rating and metadata textual and real. |
| A11Y-18 | Form labels and input purposes | Programmatic association, required and hints, applicable autocomplete tokens. |
| A11Y-19 | Form validation and correction | Text error associated with field, safe correction, focus and valid nonsecret values retained. |
| A11Y-20 | Authentication: reader and staff | Password managers/autofill/paste and actual verification supported; no prohibited cognitive barrier; RBAC unchanged. |
| A11Y-21 | Session expiration and recovery | Advance notice/adjustment where applicable, accessible reauth, safe draft preservation if supported; no auth bypass. |
| A11Y-22 | Account changes/deletion and destructive flows | Scope and consequences clear, applicable confirmation/review/reversal, accurate server outcome and denied paths. |
| A11Y-23 | Upload file and metadata | Accessible nondrag input, progress, constraints, metadata and rights review, actual success/failure. |
| A11Y-24 | PDF viewer navigation | Keyboard access to allowed reader controls, zoom/search/page state as available, safe failure/retry. |
| A11Y-25 | Representative tagged and scanned PDFs | Reading order and text availability checked; inaccessible content limitations truthful, rights-bound alternative path. |
| A11Y-26 | Learning lesson and source code | Outline/current lesson, text/code selectable and readable, keyboard scrolling/copy, no trap. |
| A11Y-27 | Practice/quiz active workflow | Question labels, selectable options, submit/review, accessible status, no color-only result. |
| A11Y-28 | Applicable quiz timing | Timing policy, adjustment/exception evidence, warnings and accessible state; server integrity maintained. |
| A11Y-29 | Media when offered | Applicable captions, alternatives, description, player controls verified, or reasoned NA. |
| A11Y-30 | Charts/KPIs and tables | Meaningful names, exact data/units/period, keyboard access, table headers, authorized data only. |
| A11Y-31 | Reader library/profile/notifications | Save/read/unread and preferences accessible, correct server feedback, no private disclosure. |
| A11Y-32 | Admin review/book/user/moderation | Full keyboard/AT permission-scoped process; clear state/change confirmation and actual persistence. |
| A11Y-33 | Support inbox/tickets/help/replies | Compose, submit, review and recover by keyboard/AT; focus stable; confidentiality maintained. |
| A11Y-34 | Consent and ad placeholder | Equal accessible choices, no focus obstruction, core controls distinct from ads; protected areas ad-free. |
| A11Y-35 | Async loading, empty, offline and failure | Meaningful visible/programmatic state, no fake success, usable retry and preserved focus. |
| A11Y-36 | Language/long text and help | Correct language, predictable help, labels wrap, no invented translations; RTL checks if released. |
| A11Y-37 | Public accessibility statement and feedback | Reachable, truthful scope/limitations, accessible actual contact/report path with data minimization. |
| A11Y-38 | Screen reader manual journey | Core process completion on recorded environment, meaningful names/updates/errors; no unresolved blocker. |
| A11Y-39 | Forced colors and system/theme settings | Necessary boundaries/states and focus still discernible; preserve preferred theme behavior. |
| A11Y-40 | Authorization/ privacy across accessible alternate views | Direct requests denied where appropriate; no leaked data via accessible text, DOM, live status or chart alternatives. |
| A11Y-41 | Full reference and route traceability | All 43 board IDs and extra in-scope states have actual mapped evidence/status; no mock-only pass. |
| A11Y-42 | Regression and release gate review | A/AA criteria inventory, functional/security tests, blocked/NA reasons, no broad claims beyond evaluated scope. |

Future-specific extensions (not implemented merely by adding this list): `A11Y-27/28` expand to Synapse if approved, `A11Y-26` extends to CodeLab editing/output, `A11Y-29` applies to any released media, `A11Y-30` extends to new analytics, `A11Y-36` extends to each actual supported translation. Add stable feature-specific tests when creating these capabilities; do not mark unreleased work passed.

### 18.1 Evidence record template

Use the existing audit/report location under `docs/` or approved test artifacts location; avoid committing huge screenshots or private records. One record per actual route/state/configuration or issue:

```yaml
case_id: A11Y-XX
criteria: []
reference_ids: []
commit: "<actual commit>"
route_and_state: "<verified route and state>"
role_and_fixture: "<synthetic scoped role>"
source: "<actual file/function or component>"
environment:
  os: "<version>"
  browser: "<version>"
  assistive_technology: "<name/version or none>"
  viewport_css_px: "<width x height>"
  zoom: "<actual value>"
  theme: "<light/dark/system>"
  motion_and_forced_colors: "<actual setting>"
steps: []
expected: "<specific outcome>"
observed: "<actual result or untested reason>"
status: NOT_RUN
severity: "<P0/P1/P2 or not applicable>"
evidence: []
owner: "<responsible person/work package>"
regression_test: "<actual test or pending>"
```

This is documentation schema, not a new data table. Keep evidence reproducible, time-stamped, commit-linked and redacted. For contrast evidence include effective color pair, ratio, criterion and component state. For manual AT report include actual spoken semantics/steps and focus behavior without private content. Link exact screenshot/report/test artifacts where available; record commands, exit status and known pre-existing failures. Never claim a test run from a proposed command.

## 19. Severity, issue handling and release gates

| Severity | Examples | Required handling |
|---|---|---|
| P0 — critical blocker | Cannot authenticate by keyboard; no accessible path to critical educational resource/workflow; trapped focus with no exit; unsafe flashes; restricted data revealed; an accessible alternative bypasses authorization. | Stop affected release; prioritize root cause, regression and verified equivalent path. Escalate privacy/security under `SECURITY.md`. |
| P1 — major | Applicable WCAG A/AA failure, broken modal restore, unreadable text/controls, unlabeled actions, missing required captions/data alternative, reflow hides necessary action. | Fix before claiming conformance or releasing affected scope under the accessibility gate; document and resolve dependent scope. |
| P2 — improvement | Internal preference beyond AA not met (e.g. 44px preferred target but verified 2.5.8 exception), noncritical visual improvement, future localization not in released scope. | Prioritize and document with owner/schedule; ensure no hidden A/AA failure. |

A P0/P1 issue can span multiple routes; fix shared root component first. Do not downgrade a failure to meet a date. A temporary workaround may help users, but is not automatically a conforming alternate version and does not erase a failure. An owner may approve a reduced release scope that is actually safe, functional and independently evaluable; an owner cannot waive a normative failure while claiming WCAG conformance. If applicable law imposes more, follow that legal requirement. Document affected pages/processes, known limitations, mitigation and realistic next steps. Never gate student access behind an inaccessible process because the deadline is close.

### 19.1 Seven-day alignment (20–26 November 2026, per `PHASES.md`)

| Day | Accessibility work package | Gate / required evidence |
|---|---|---|
| 1 — baseline | Identify shared components, route/role map, current tests/AT availability, actual CSS tokens. Establish baseline and blockers. | G0: safe fixtures, scope, evidence plan; no production changes. |
| 2 — public | Keyboard/AT and contrast pass on home, search, library, account, reader and learning components, map U01–U21. | Document before/after and functional regressions. |
| 3 — staff | Admin and Official Support A01–A15/S01–S07, task-first layout, forms, tables/charts, permission-denial paths. | G1: core permitted flows usable and security maintained. |
| 4 — stabilization | PDF corpus triage, rights/privacy boundaries, auth/timeouts, consent, reduced motion, zoom and reflow; fix cross-cutting defects. | G1/G2: scoped tests and real issue evidence. |
| 5 — docs/QA | Update actual accessibility statement, acceptance matrix, test commands and CI checks if permitted; report unresolved/legal constraints. | G2/G3: reproducible reports, truthful eligibility; ads remain off absent approval. |
| 6 — conditional Synapse | Only if mandatory gates pass and new scope approved. Review accessible practice design/timing/question bank; no duplicated engine or forced launch. | Future functionality remains conditional. |
| 7 — release candidate | Re-run complete core processes, relevant manual AT/browser matrix, regression and severity review. | G4: founder approval and scope-qualified outcome. |

Phase 20 multilingual expansion is a long-term readiness stage, not permission to delay current accessibility. Advanced internationalization, complete document remediation and exhaustive device/AT verification may need more than one week. If evidence or devices are unavailable, record `BLOCKED` and narrow the release claim/scope rather than invent results. Preserve the original 22-phase priority/dependency model.

## 20. Maintenance, metrics and regression prevention

- Add accessibility requirements to each feature's definition of done. Every new component should have accessible semantics and interaction documented once in the design system, tested in shared templates and exercised in at least one real end-to-end process. Add tests to the existing harness before introducing a different one.
- Measure scoped route/state test coverage, count of verified open A/AA failures by severity, age of unresolved issues, keyboard/AT core-process completion evidence and accessibility-report resolution. Denominators must be explicit. Do not present scanner score or number of automated rules as compliance percentage. Do not infer disability prevalence from usage data.
- Re-evaluate after changes to shared base templates, CSS tokens/theme, modal/nav widgets, authentication, PDF engine, consent, ads, assessment engine, role workflow, dependencies, and new languages. Invalidate stale evidence when implementation affecting it changes.
- Keep accessibility statements and limitations aligned with actual release. Review content when document sources/revisions change; keep status date and evidence. Track dependency accessibility risks and provider changes; preserve a safe alternative and report regressions.
- No unapproved telemetry, cookies, third-party processing, package changes, schema changes or operational commitments. Preserve privacy and actual budget. Log only minimal aggregated or redacted evidence. Accessibility testing itself must not create public indexes, production mutations, costs or sensitive exports.

## 21. Codex implementation and review instructions

For each new task, read `AGENTS.md`, the applicable sections of the master engineering policy, approved `DESIGN_SYSTEM.md` and `LAYOUT.md` plus the relevant parts of this document. Do not load all 43 images or the entire roadmap for a small fix. Use the reference IDs and actual component path to scope the task; leverage an up-to-date repository graph if legitimately available. Preserve current worktree and in-flight redesign changes.

1. **Understand:** State task, role, affected process, criterion IDs, relevant design reference and exact files to inspect. Check actual current implementation and existing tests.
2. **Plan and protect:** Describe minimal change, expected interaction, security/privacy implications, tests and rollback. Get permission for any material scope expansion, new dependency, migrations, destructive changes, merges/pushes or production deployment under master policy.
3. **Build:** Prefer native controls and scoped semantic fixes, reuse existing tokens, maintain responsive reading/focus order, real authorization/data, no fake content or duplicate screens. Avoid blanket CSS overrides and insecure accessibility fallbacks.
4. **Verify:** Run actual relevant tests in safe environment; manual keyboard and AT flows, zoom, contrast, state and role checks as appropriate. Compare before/after, document exact commands and outcomes. If environment unavailable, mark not run; never fabricate screenshots or spoken output.
5. **Report:** Provide changed files, issue/criterion IDs, evidence links, tests, residual gaps, privacy/security implications and next steps. Update existing documents/ledger only as authorized; if implementation contradicts approved spec, surface it rather than silently changing the spec. Do not claim production success or full conformance before evidence.

### 21.1 Reusable scoped prompt

> Inspect the existing DocoDive implementation for the approved pages and states only. Follow `AGENTS.md`, `docs/MASTER_PROMPT.md`, `docs/ACCESSIBILITY.md`, `docs/DESIGN_SYSTEM.md`, and `docs/LAYOUT.md`; cite real source paths and the relevant reference IDs. Preserve current Flask/Jinja, TiDB/R2, existing routes, permissions, design direction, user data and tests. First create an evidence-backed accessibility inventory (WCAG 2.2 A/AA criteria, `A11Y-*` cases, actual status and severity), including keyboard, names/roles, contrast, zoom/reflow, focus, and screen reader evidence where available. Propose minimal scoped fixes, prioritize blocked user journeys and correct shared components rather than duplicating pages. Implement only authorized reversible local scope; no production actions, new dependencies, secrets disclosure, paid accommodation or unrelated redesign. Test with synthetic fixtures and the existing harness; record exact commands/outputs and manual steps. Report unverified/blocked cases and known limitations. Do not claim full WCAG conformance, test success or release approval without evidence.

## 22. Authoritative references and document provenance

Normative source and guidance (consult current official versions when implementation or legal interpretation depends on them; accessed for this draft where relevant):

- W3C, [WCAG 2.2 Recommendation](https://www.w3.org/TR/WCAG22/) — success criteria and conformance requirements; primary source for thresholds and exceptions.
- W3C WAI, [What's New in WCAG 2.2](https://www.w3.org/WAI/standards-guidelines/wcag/new-in-22/) — new focus, dragging, target size, help, redundant entry and authentication guidance.
- W3C WAI, [WCAG 2 overview](https://www.w3.org/WAI/standards-guidelines/wcag/) — standard structure, supporting guidance and evaluation context.
- W3C WAI, [ARIA Authoring Practices Guide](https://www.w3.org/WAI/ARIA/apg/) — interaction patterns; not a substitute for WCAG or real AT testing.
- W3C WAI, [Accessible Names and Descriptions](https://www.w3.org/WAI/ARIA/apg/practices/names-and-descriptions/) and [Combobox Pattern](https://www.w3.org/WAI/ARIA/apg/patterns/combobox/) — naming and keyboard model.
- W3C WAI, [Modal Dialog Pattern](https://www.w3.org/WAI/ARIA/apg/patterns/dialog-modal/) — focus and modal semantics.
- W3C WAI, [Conformance Evaluation and Reports](https://www.w3.org/WAI/test-evaluate/conformance/) — scope/evaluation/report methodology.
- W3C WAI, [Techniques for WCAG 2.2 (PDF)](https://www.w3.org/WAI/WCAG22/Techniques/#pdf) and [PDF3: Correct tab and reading order](https://www.w3.org/WAI/WCAG22/Techniques/pdf/PDF3.html) — examples for content evaluation, not automatic conformance.

Project inputs inspected in preparing this document: owner-supplied tree of 19 November, `AGENTS.md`, `MASTER_PROMPT.md`, `PRD.md` (research draft), `LAYOUT.md`, `DESIGN_SYSTEM.md` (reference version), latest UI/UX visual audit, `PHASES.md`, `SECURITY.md`, `CONTENT_POLICY.md`, `BUSINESS_MODEL.md`, `CODING_STANDARDS.md`. The 43 reference IDs/titles are taken from the latest audit; this document is not a fresh pixel-by-pixel ZIP inspection. No local application source execution or provider account action was performed. Proposed defaults (severity, QA minimum, touch size, catalog status labels, feedback workflow) are engineering recommendations subject to founder review, not claims of implemented features or binding support commitments.

## Appendix A. Reference palette contrast examples

The following values are calculated from opaque color pairs explicitly present in the recovered design specification. They are reference calculations only, not measurements of current rendered components. Formula: convert each sRGB channel in 0–1 to linear light using `c/12.92` when `c ≤ 0.04045`, otherwise `((c+0.055)/1.055)^2.4`. Relative luminance is `0.2126 R + 0.7152 G + 0.0722 B`. Ratio = `(Llighter + 0.05)/(Ldarker + 0.05)`. Use unrounded ratio for threshold decisions; sample pair use is illustrative. Recheck actual token mapping, adjacency, transparency, theme and state before release.

| Proposed pair / purpose | Foreground | Background | Ratio | Example threshold | Result for this pairing only |
|---|---|---|---:|---:|---|
| Primary button text | `#FFFFFF` | `#2554E8` | 5.98:1 | 4.5:1 | Meets |
| Light headings | `#101A3C` | `#FFFFFF` | 17.00:1 | 4.5:1 | Meets |
| Light body | `#273557` | `#FFFFFF` | 12.12:1 | 4.5:1 | Meets |
| Light muted text | `#52627F` | `#F6F8FE` | 5.80:1 | 4.5:1 | Meets |
| Success text | `#177754` | `#FFFFFF` | 5.52:1 | 4.5:1 | Meets |
| Warning text | `#97640A` | `#FFFFFF` | 5.07:1 | 4.5:1 | Meets |
| Danger text | `#B4233C` | `#FFFFFF` | 6.47:1 | 4.5:1 | Meets |
| Gold badge as required graphic on white | `#D4A017` | `#FFFFFF` | 2.38:1 | 3:1 | Below |
| Blue support badge as required graphic on white | `#1685E8` | `#FFFFFF` | 3.78:1 | 3:1 | Meets |
| Light border as sole required input boundary | `#DCE4F2` | `#FFFFFF` | 1.28:1 | 3:1 | Below |
| Dark primary text | `#F4F7FF` | `#18223B` | 14.72:1 | 4.5:1 | Meets |
| Dark secondary text | `#B8C5E0` | `#18223B` | 9.09:1 | 4.5:1 | Meets |
| Dark interactive text | `#89A6FF` | `#18223B` | 6.73:1 | 4.5:1 | Meets |
| White text on dark strong brand | `#FFFFFF` | `#547CF8` | 3.74:1 | 4.5:1 | Below |
| Dark border as sole required input boundary | `#31405D` | `#18223B` | 1.52:1 | 3:1 | Below |

A low-contrast decorative border or logotype is not necessarily a criterion failure; the same pair used as the only necessary input boundary or meaningful status graphic may be a failure. A badge can have a separate accessible name and visible text with stronger contrast; assess actual role and context. Do not declare the whole palette inaccessible or compliant based on this table. Fix only actual required pairings in a verified implementation, preserving the approved visual language.

**End of policy — founder approval and implementation verification pending.**
