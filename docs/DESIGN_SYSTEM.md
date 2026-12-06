# Existing application design system

## Proposed learning, feedback and recognition patterns

Use existing tokens, local Phosphor icons and button variants in both themes. A distinct practice/assessment label sets feedback expectations. Pair status text and icons, visible focus, readable contrast and native answer groups. Announce saved answer, graded result and errors concisely. Progress bars identify the actual numerator and denominator. Syntax colors supplement readable escaped code. Use the [achievement visual system](#advanced-achievement-visual-system) for tier/category identity and text for earned, locked, featured, retired and unavailable states. Motion is optional and reduced-motion behavior remains testable.

**STRICT Reference-Lock Mode.** Approved boards are the visual specifications. Use the existing tokens and components to match board composition, density, type hierarchy, icon roles, spacing, alignment, surfaces, borders and states. Where an existing component differs, scope the adaptation to the affected surface and verify reflow, theme contrast and focus. Preserve author content and real data. Record exceptions and their rationale in the visual ledger. [Reference acceptance workflow](MASTER_EXECUTION_PROMPT.md#strict-reference-lock-mode)

For a scoped design review, use UI/UX Pro Max for targeted research and the Impeccable audit and critique guides for component review. Keep typography, colors, layout and interaction decisions grounded in the approved board, existing tokens and verified application capabilities. [UI/UX skills workflow](UI_UX_SKILLS.md)

The approved direction is the existing Python lesson layout with the locally installed landing-page-design skill's typography, spacing, radius and motion scales. The application remains Flask/Jinja.

- Public source: `static/css/design-system.css`, loaded after existing page styles. Studio and Support consume their scoped semantic aliases in `admin-tokens.css`.
- Poppins regular/medium/semibold/bold are local files, with `font-display:swap` and an OFL license. No Google Fonts request is needed by the shared public base.
- Named heading, title, body, caption and button tokens use the established discrete scale. Body text is 16px; small descriptive text is generally 14px, with 12px reserved for short labels. Layout widths are constrained for readable lines and content.
- Public light surfaces use white and soft blue/purple accents; dark surfaces use neutral slate with readable blue/purple controls. Components consume `--ui-*` roles from `tokens.css`. Studio uses `--studio-*` roles. Gold/blue role labels also contain text.
- The shared public/Studio leaderboard uses component roles for a cream canvas, sage podium bars and coral standing summary, with corresponding darker roles. Local appearance aliases keep global theme text rules paired with the actual component surface.
- Studio uses a pale blue workspace, blue primary actions, purple section accents and slate dark surfaces. Tables with either `studio-table` or legacy `table` classes receive the same spacing, borders and type. Nested workflow forms do not introduce another card border.
- Overview totals are authenticated real counts with an explicit unavailable/retry state. Recent additions and work queues precede the secondary recorded activity graph. Email presentation lives in `email_design.py`, with complete plain text alternatives and no external icon dependency.
- Spacing uses the shared 4/8/12/16/24/32/48/64 scale; surfaces generally use 8px or 16px radius. Course navigation, forms, cards and About tiles use the same primitives.
- Icons are locally bundled Phosphor regular outline assets under MIT. Both public and Studio Jinja macros use `user/_icons.html`. Legacy stroke SVGs keep their rendering rather than being affected by the filled path rules.
- Native focus outlines, minimum touch sizes, disabled/busy states and reduced-motion behavior remain visible. Decorative transforms are disabled for reduced motion.
- Covers and avatars have fixed slots and local fallback images. A failed fallback is not retried recursively. Book title/author/action slots align independently of image dimensions.
- Native Learning Hubs dialog keeps mobile users on the current page, supports Escape and restores opener focus. Without native dialog support, `/learn` remains a navigable fallback.
- Each document keeps its own skeleton composition. Support login, OTP, invitation, dashboard and member pages have their own skeletons. Cached back/forward restores use the destination document's own loader.

This document describes implementation decisions, not browser certification. The complete viewport/theme/200% zoom verification matrix is tracked separately in the delivery report.

## STRICT Icon & Button Consistency

Compare every icon and button individually on all 43 boards. Match the approved outline or fill, effective stroke weight, dimensions, optical alignment, colors and active/inactive state. Preserve reference hierarchy, icon-to-label spacing, radius, surface, border, hover, focus and responsive arrangement. Use the local regular-weight Phosphor SVGs and shared Reader/Studio Jinja macro by default. Retain approved illustrations, brand marks and the verified badge. Prefer one icon family per surface. Use decorative glyphs only when a reference or recognizable action warrants them.

| Context | Action and existing shared icon name |
| --- | --- |
| Navigation | Home `home`, catalogue `library` or `book`, search `search`, categories `grid` or `layers`, profile `user`, settings `settings`, notifications `bell`, dashboard `grid` |
| Book actions | Preview `eye` (or the approved play glyph on existing reader surfaces), details `info`, Read Online `book`, download `download`, save `bookmark`, favorite `heart`, share `share`, ratings `star` and `star-filled`, reviews `message` |
| Catalogue controls | Grid `grid`, list `list`, filters `filter` or `sliders`, previous/next `chevron-left` and `chevron-right`, clear or close `close` |
| Staff operations | Edit `edit`, delete `trash`, approve `check-circle`, reject `close` with a visible label, pending/history `clock`, upload `upload`, export `download`, security `shield`, permissions `lock`, reports `chart`, sign out `logout` |
| Subject directory | Reuse `category_icon` from `user/_icons.html` for a known category. Unknown subjects retain their real names alongside the neutral layers glyph. |

The QR symbol in Quick Preview uses its existing labelled JavaScript control. Support headset, sort glyph, overflow and archive require a semantically precise local shape if needed on a future board. Document the mapping and license before adding a missing asset. The current vendor notices are in `static/vendor/phosphor/LICENSE` and `static/vendor/bootstrap-icons/LICENSE`. Existing Bootstrap Icons fonts and JavaScript glyphs are legacy paths to audit board by board. [Bootstrap Icons license](https://github.com/twbs/icons/blob/main/LICENSE) · [Lucide license](https://github.com/lucide-icons/lucide/blob/main/LICENSE)

Use the shared primary, secondary, outline, ghost, icon-only and destructive variants. Reserve primary for the principal action and destructive styling for destructive operations. Icon sizing roles are 16 px compact, 18 px regular and 22 px navigation. Use 6 px compact or 8 px regular label gaps. Keep approximately 44 px touch targets and adjust optical size by reference. Use links for navigation and buttons for actions. Give icon-only controls an accessible name and useful visible or hover/focus guidance. Hide decorative SVGs from assistive technology, expose selected state, keep visible focus and provide text alongside critical state. Distinguish disabled and busy states and prevent duplicate mutations through the existing client guard and server-side checks.

## Layout, clarity, engagement and performance

Keep primary actions and useful content visible early. Follow the reference's section order, alignment and proportions at each width. Use scannable labels and headings, and preserve essential help, validation and security messages. Let real covers, relevant illustrations and clear hover, selection and empty states carry visual interest. Reserve media dimensions, load critical art without delay and defer noncritical images when appropriate. Validate rendering with comparable baseline and revised measurements. [Layout verification](LAYOUT.md)

## Advanced achievement visual system

**Proposed.** Extend existing color, typography, radius and icon tokens. Phosphor stays the sole ordinary interface icon set. Reward assets are a separate locally hosted original SVG set specified by the [badge catalogue](ACHIEVEMENT_CATALOG.md). Eight silhouettes and unique central motifs identify categories and individual badges, with consistent `viewBox`, readable display sizes and restrained layers. Use 36–48 px thumbnails and a larger detail emblem with reserved dimensions. Sanitize and optimize trusted SVG files, strip script, listeners, external references, remote fonts and unused metadata. Use names as adjacent text or alt when the image is the only label. Avoid autoplay, confetti and persistent effects.

| Tier | Border and form cue | Visible state and theme |
| --- | --- | --- |
| Bronze · Foundation | Single warm metal outline and simple rim | Caption and icon remain visible in light/dark. |
| Silver · Intermediate | Double cool outline with inset notch | Retain contrast with a distinguishable shape. |
| Gold · Advanced | Satin warm border with two cut corners | Avoid glare or similar colors between earned/locked. |
| Platinum · Expert | Cool faceted edge with shield ridge | Use text and pattern in reduced color. |
| Diamond · Elite | Distinct facet with a paired highlight | Keep fine edges legible at thumbnail size. |
| Legendary · Exceptional | Crown-supported rim with rich outline | Restrained depth, no ongoing animation. |

Use earned with a check and text, locked with a lock plus requirement, in progress with a labelled progress indicator, and unavailable/retired with plain descriptive copy. Rarity labels are qualitative unless measured privacy-approved counts exist. XP emblem shows level/title and a named progress element with current/target text, including exact boundary behavior. Calendar/heatmap cells show text or patterned states plus date list and legend. Rank podium shares tied labels, supports fewer than three eligible rows and uses the same metric as the table. Book cards reuse existing real cover and authorized CTA patterns. Lifecycle timeline has ordered times, observable status and distinguishable pending/failed steps. Admin rows use shared tables, status labels, visible focus and non-color action warnings. No asset or control creates a supported capability until its approved source exists.
