# Verification and local fixtures

## Proposed educational platform acceptance and traceability

Rows specify required tests after implementation. Historical UI and regression evidence remains in [Memory](MEMORY.md). Run focused tests first, then guarded full regression on application changes. Record command, revision, fixture or staging context, failures, skip count, browser evidence and recovery proof.

| ID | Canonical documents | Phase and gate | Required passing evidence |
| --- | --- | --- | --- |
| LRN-01 | [PRD](PRD.md#intelligent-learning-synapse-assessment-and-student-analytics), [Layout](LAYOUT.md#proposed-educational-workspace-states) | 12 · E1/E3 | Retained lessons, revision-aware required sets, resume, disabled/private state, legitimate progress and owner isolation across disposable sessions. |
| ASM-01 | [Architecture](ARCHITECTURE.md#proposed-integrated-assessment-and-activity-boundary), [API](API.md#proposed-learning-and-assessment-operations) | 10 · E3 | Timeout, mismatched option, answer redaction, foreign owner denial, dual-tab submit, rollback, ambiguous response and deterministic score with skipped/zero denominator. |
| QB-01 / GOV-01 | [Database](DATABASE.md#proposed-assessment-schema-and-integration-keys), [RBAC](RBAC.md#proposed-permissions-for-the-two-extensions), [Content](CONTENT_POLICY.md) | 11/12 · E1/E3/E6 | Reviewed publication only, rights/provenance, rejected imports, exact snapshot after edit/retire, least-privilege disclosure and staff audit. |
| ANA-01 / PLN-01 | [PRD](PRD.md#proposed-measurement-rules), [Layout](LAYOUT.md#proposed-educational-workspace-states) | 13 · E3/E6 | Comparable versioned denominators, insufficient data, stale projection, deterministic task priority and private bounded reads. Accessible table and meaningful keyboard/no-JS fallback. |
| ENG-01 | [Achievement catalogue](ACHIEVEMENT_CATALOG.md), [Architecture](ARCHITECTURE.md#proposed-integrated-assessment-and-activity-boundary) | 05/09/13/18 · E3–E7 | Each stable threshold N−1/N/N+1, one award/XP/qualifying day/retry, adjacent XP bands, UTC days and late events, rank ties and snapshot replay, flags, consent withdrawal and revoked evidence. |
| ALC-01 | [PRD](PRD.md#account-deletion-journey-and-a13), [Privacy](PRIVACY_COMPLIANCE.md), [Recovery](DISASTER_RECOVERY.md) | 04/09/16 · E2/E7 | Restore versus delete race, blocked protected account, verification and session revocation, provider failure, privacy/cache invalidation and documented coordinated recovery. |
| Reference acceptance | [Layout](LAYOUT.md), [Coverage](REFERENCE_COVERAGE_MATRIX.md) | 01/02/06 · G1/G2 | Compare every original panel, classify unsupported dependencies and record separate owner acceptance. Validate 1440/768/390/320 px, both themes, keyboard/focus/reduced motion/native Edge 200% and supported no-JavaScript states. Distinguish replay and verify physical devices/assistive technology separately. |

Benchmark repeated comparable LCP, CLS, INP, TTFB, first content, interaction readiness, requests, bytes and bounded query count. Keep current local budgets. Field p75 targets are LCP ≤2.5 s, INP ≤200 ms and CLS ≤0.1. Local fixture evidence cannot establish production values. [Core Web Vitals](https://web.dev/articles/vitals) · [WCAG 2.2](https://www.w3.org/TR/WCAG22/)

The repository uses Python `unittest` plus Node checks launched by selected tests. Day 1 used Python 3.12.14 and Node 24.20.0. The existing dependency environment at `D:/MY PROJECTS/Zakki Collection/.venv` supplied the manifest-pinned Flask, MySQL connector and related packages after the original checkout interpreter was denied.

Commands to run from the active worktree with a verified local Python environment:

```powershell
python -B -m unittest discover -s tests
python -B scripts/studio_design_preview.py --check
```

The Day 1 local evidence directory contains `isolated-baseline.py`. It rejects the real `app` import and outbound Python socket operations and runs the suite or the staff fixture. Most endpoint behavior is exercised using isolated Flask test clients, disposable SQLite or stubs. Browser previews in `scripts/reader_ui_preview.py` and `scripts/studio_design_preview.py` use representative fixture records. Use separate browser contexts and block external requests for visual comparisons.

The pre-edit baseline passed 440 tests. The final Day 1 run of `isolated-baseline.py suite` passed 441 tests in 168.441 seconds. The independent Studio fixture rendered 30 screens and checked 27 chart responses and 120 denied fixture mutations. Browser capture and interaction evidence covers representative screens and the current homepage and book-detail corrections. See the ledger for links between check results and scope.

Current checks distinguish fixture coverage, screenshot evidence and actual authorization. End-to-end staging with TiDB, private R2 and mail, real assistive technology and full per-panel/viewport/theme coverage remain release prerequisites. See [execution memory](MEMORY.md) and [visual coverage](DOCODIVE_VISUAL_COVERAGE.md) for evidence locations and status.
