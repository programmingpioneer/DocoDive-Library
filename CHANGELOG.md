# Changelog

## Unreleased · 21–24 November 2026

- Added a guided Reader deletion request and a private status receipt in the submitting browser. Verification, the request, session revocation and notification queueing commit together.
- Added searchable Studio deletion queues and request details with recorded decisions. Approval replay preserves its original actor and time. The archive hides expired entries even when maintenance has yet to purge them.

- Added a split Help Content review workspace on desktop and a focused revision view on mobile. Studio counts use saved revision states and the live publication pointer.
- Help Content retains invalid review feedback for correction, distinguishes historical and live revisions, and gives staff a safe way to reopen a revision after a publication failure. Decision retries with conflicting feedback return a conflict.

- Aligned Studio catalogue filters and counts with actual publication status. Added responsive catalogue cards, read-only metadata review links and a staff removal history.
- Metadata edits now detect stale forms before saving. Catalogue removal requires a reason, and each edit or removal saves its audit entry in the same transaction as the catalogue change.
- Added Help Content revision status filters. Published Versions links to the exact live revision while an unpublished draft is in progress.
- Added Book Approvals status and category filters, a submission review with private PDF preview, and recorded rejection reasons. A decision, its audit entry and the uploader notification now save together. Duplicate decisions return a conflict.
- Added status-specific empty issue queues and recorded outcomes for resolved tickets. The moderation audit now filters removals by content type and email status and shows committed removal details.

- Added a dedicated Support ticket form and a desktop preview for Studio escalations. Failed submissions preserve ticket drafts, and retrying a note or escalation avoids duplicate audit entries.
- Added a safe return to the ticket when removal approval is interrupted. Approval, moderation audit and notifications still commit together.
- Added dedicated views for team access, invitations and session history. Support revocation now ends the member’s Support sign-in, and cancellation records an audit event only when a pending link is cancelled.
- Made Cancel the initial focus for destructive confirmation, kept keyboard focus inside the dialog and restored focus on dismissal.
- Fixed the account settings links so keyboard focus lands on the selected heading and the sticky phone header leaves it visible.
- Improved Admin Studio and Official Support verification feedback and made password visibility controls available when their script is ready.
- Consolidated catalogue filters into a desktop sidebar and a phone disclosure. Applying or clearing filters uses the existing search and catalogue routes.
- Restored password recovery form submission without JavaScript. Simplified code entry and retry feedback, and made new-password visibility controls keyboard operable.

- Began the seven-day execution reset on the existing DocoDive worktree at `977998c`. Imported the approved reference documents from the original checkout with their existing wording and established the Day 1 evidence ledger.
- Verified the 43-board archive and saved the existing worktree patch and untracked source before implementation. Added the first as-built versions of the technical and recovery documents.
- Corrected the isolated homepage preview so it renders landing, matching and empty-search states separately. Shortened visible mobile section links to preserve space for headings while retaining full accessible link names and desktop labels.
- Moved keyboard focus to the selected Book Details panel when opening its section link. Verified that the heading stays visible below the fixed header in local mobile and desktop Edge checks.
- Existing UI and workflow changes remain under review for the release candidate. See [execution memory](docs/MEMORY.md) and [visual coverage](docs/DOCODIVE_VISUAL_COVERAGE.md) for the current verification state.

## Source history

- `977998c` incorporates the default-light-theme and SEO-guide changes.
- `73c1909` restores Render process health checks.
- `ca6e946` addresses legacy PDF downloads and reader previews.
- `97eb6c2` separates Admin Studio and updates the reader experience.
