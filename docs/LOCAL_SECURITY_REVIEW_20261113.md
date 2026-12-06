# Focused source security review

13 November 2026. Guidance: locally installed Cloudflare `security-audit` skill. This is a focused implementation review of the requested boundaries, not a completed independent penetration test or comprehensive audit. No live/staging probes, credentials or configured services were used. Local regression tests are implementation tests, not hardened exploit reproductions.

## Source boundaries reviewed

| Boundary | Implementation decision and evidence |
|---|---|
| Studio vs reader vs Support | Separate session identities. Verified accounts and server-side grants are checked at protected requests; reader cookies do not grant workspace access. Support access does not imply Studio access. Explicit revocations override legacy Studio settings. |
| Owner delegation | Only the verified configured owner creates/revokes invitations and grants. Invitation tokens are hashed, expire, are single-use and bind to verified personal email. Reissuing invalidates older invitations. |
| Writes and CSRF | Team POST endpoints require a session CSRF token. Existing Studio endpoints keep existing authorization/CSRF. Reply SQL is parameterized; type-to-table mapping is a fixed allowlist. Failed writes do not produce successful responses. |
| Official replies | Both new and legacy reply routes delegate to one transactional service. A locked target plus a unique submission key prevents repeated publication. Actual responder IDs are private audit data. Edits/removals require Support and add actor events. |
| Sessions and telemetry | Password fingerprints, role checks, expiration, replay-resistant sequence values and server time bounds constrain sessions. Visibility/focus signals remain client assertions; this is approximate operational telemetry, not proof of human work. |
| Previews | The refresh endpoint checks book approval before selecting the latest three reviews. API-derived text is rendered with DOM textContent or Jinja escaping. Refresh failures preserve a confirmed submitted review's status. |
| PDF delivery | Existing same-origin authenticated routes resolve approved book references, constrain storage key prefix/type, avoid exposing storage credentials and return PDF/error responses rather than embedding the homepage. Storage failure and range handling have isolated regression coverage. |
| Uploads | Existing PDF/image extension, signature, size and image decoding boundaries remain. New cover layout/fallback code changes presentation, not upload authorization. Actual PDF parsers remain a dependency security and deployment isolation responsibility. |
| DB outage | Bounded lazy connection acquisition, finite driver timeouts, no write retries, sanitized 503 responses and request-local failure state. Static known curricula/help do not require optional account/content lookups. Protected actions still deny when authorization cannot be verified. |

## Review corrections

- Routed legacy Official writes through the actor-audited service rather than retaining an unrecorded alternate write path.
- Added fail-closed role checks for deletion protection, including Support grants.
- Made team error rendering reuse already-resolved context rather than re-enter a failed DB lookup.
- Included all 20 known subjects in the DB-free curriculum allowlist.
- Excluded team workspace page activity and Official account download history/points from reader metrics.
- Checked revocation of a team session after its final workspace permission is removed.
- Protected Support-only and previously managed identities from non-owner Studio edits, independently of email-verification state.
- Removed the obsolete role editor under the new workspace and rejected crafted legacy role changes before writes.
- Bound heartbeat updates to the explicitly selected, server-validated workspace identity when both login cookies exist.
- Published bounded, escaped Official responses on the public general-reviews page; blocked ordinary Official reader mutation paths and the legacy history API.

An independent source reviewer rechecked the seven integration findings reported during implementation and found no remaining actionable issue in those corrections. This is scoped source verification, not an independent whole-project security certification.

## Needs operator validation

TiDB migration compatibility, actual mail delivery, remote object permissions, runtime resource isolation, production proxy/TLS configuration and dependency advisories were not established through this local source review. Browser visual/accessibility checks across the full requested viewport/theme/zoom matrix remain pending while the browser connection is unavailable. No severity-rated vulnerability claim is made from these unverified deployment facts.
