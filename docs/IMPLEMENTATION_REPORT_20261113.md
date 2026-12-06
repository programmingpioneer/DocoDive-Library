# DocoDive implementation delivery

13 November 2026. Changes are local and uncommitted in the existing worktree. No GitHub push, deployment, configured database migration or actual email/storage test was performed.

## Implemented

| Approved area | Local implementation |
|---|---|
| Consistent visual system | Local Poppins, shared MIT Phosphor macros, named typography/spacing/radius/motion roles, neutral light/dark surfaces, focus and reduced-motion states. Public, Studio and Support shells consume the system. |
| Learning | Shared Python-style guide/practice presentation; eight previously incomplete subjects have 20 beginner, 20 intermediate and 20 advanced lessons, with exactly matched practice. Desktop contents scroll independently; mobile contents remain expandable. |
| Discovery | Homepage mobile strip, compact buttons elsewhere, and mobile navbar trigger open one native subject dialog on the current page. The existing `/learn` directory is a fallback. |
| Books and images | Uniform cover/title/author/action slots, local broken-image/avatar fallback with no retry loop, aligned About cards, three latest preview reviews and refresh after confirmed submission. |
| Official workspace | Dedicated dashboard/menu, real bounded counters/trends/charts, top suggestions, top downloaded/viewed books, real reader rankings and public replies under the Official identity. Public general-review responses are now visible on `/reviews`. |
| Team authorization | Personal password plus email OTP, independent Studio/Support roles, owner-controlled expiring invitations/revocation, Gold/Blue labels, protected team identity editing and deletion controls. Legacy role editing cannot bypass the new grants. |
| Audit | Private responder attribution, login/logout, separately bound Studio/Support heartbeat identities, bounded visible active-time estimates, idle/credential/revocation checks and scheduled 90-day retention. Notification mail is queued atomically with a new Official suggestion reply. |
| Official exclusions | Personal library menus/routes, reader points/streak/history and ordinary public mutations are excluded or denied. Operational audit remains. |
| Reliability | No eager remote connection pool, finite connector timeouts, per-request reuse/settings/failure cache, DB-free known static curricula/help, sanitized retryable failures and fail-closed protected actions. |
| Studio | Existing 14-page rebuild plus authentication/edit screens, scoped charts, responsive navigation and page-specific skeletons preserved and integrated. |
| SEO/security | Existing site-specific Roman Urdu SEO guide; useful metadata/canonical/internal links; focused Cloudflare-guided source review and independent correction review. No ranking guarantees or claim of a complete penetration test. |

## Verification

The complete local suite passed **295 tests** in `deliverables/admin-rebuild/final-verified-tests.log`. A subsequent image-recovery test passed separately in `deliverables/admin-rebuild/asset-fallback-tests.log`, including preview covers and Studio avatars. These use disposable SQLite/fakes and Node DOM fixtures, without importing configured `app.py`. Coverage includes source rendering, templates, previews/races/CSRF, curricula and practice progress, role separation, invitations, revocation, duplicate replies, protected team editing, dual-login activity attribution, DB failure and PDF boundaries.

`deliverables/admin-rebuild/source-render-audit.json` separately records 18 Studio screens, 42 chart states and 72 rejected mutation attempts in the read-only fixture. Source/render checks do not prove browser layout. Changed JavaScript files were syntax checked with Node. `git diff --check` is also used for whitespace verification.

The final source/render audit and whitespace check passed. Direct palette calculations checked eight text/control pairs per theme: minimum 7.17:1 in light and 8.77:1 in dark. This validates the selected token pairs, not every composed browser element.

Independent source review identified seven integration defects during implementation; all seven corrections were rechecked with no remaining actionable issue in that correction scope. This review was source-only.

## Pending checks and operator steps

| Check | Status |
|---|---|
| 375px / 390px phone, both themes | Pending final browser verification |
| 768px tablet, both themes | Pending final browser verification |
| 1440px desktop and 3840px 4K, both themes | Pending final browser verification |
| 200% browser zoom, real keyboard navigation and native dialog focus | Pending final browser verification |
| Real broken-image rendering, scrolling and final screenshots | Pending final browser verification |
| TiDB DDL/schema compatibility | Operator must apply and verify the additive migration |
| Real invitation/OTP/notification delivery and storage | Not exercised against configured services |

Chrome's control connection became unavailable. Earlier isolated preview spot checks predate the final token/integration changes and are not final signoff. The complete requested browser matrix is therefore not marked passed.

Before enabling the new workspace, follow `docs/TEAM_WORKSPACE_MIGRATION.md` and apply `migrations/20261112_team_workspace.sql` to the intended database. Then use `/admin-studio/login`, `/official-support/login` and owner-only `/official-support/team`. Schedule existing account maintenance for the documented retention behavior. Credentials and `.env` contents must remain private.

The pre-existing `fly.toml` deletion and supplied design exports were preserved. Runtime code and regression tests were retained where needed; unrelated project files were not removed as cleanup. GitHub integration remains a separate instruction.
