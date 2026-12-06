# Proposed achievement catalogue

## Cross-system eligibility review

The 60 stable badge IDs, six tiers, thresholds and original source contracts below remain proposed and unchanged. Learning and practice definitions activate individually only after an approved versioned source produces the required committed evidence. A server-graded assessment does not by itself qualify a LESSON, PATH or PRACTICE rule without the approved mapping. Revise metadata or motif presentation without rekeying the entitlement. Validate artwork silhouette and label in both themes, and leave Open Badges export outside initial scope. [Open Badges 3.0](https://standards.1edtech.org/open-badges/specifications/standards/v3p0)

**Status: Proposed · 29 November 2026 PKT.** This is the canonical 60-badge inventory for the [PRD](PRD.md#advanced-engagement-achievements-and-account-lifecycle--29-november-2026). All new definitions remain unavailable for earning until their source, policy, privacy and rollout gates pass. Keep existing nine derived milestones and saved badge choices under their existing keys. The legacy earned/selected “Book Collector” belongs to the download-link metric. The proposed contribution badge keeps a distinct stable ID and appears as “Book Collector · Book Contribution” where the names could be confused. No inferred award timestamps or automatic legacy conversions.

## Rule fields inherited by every row

Each row is the individual specification for one badge. Its section provides category and base silhouette, its ID is immutable, and its source code selects the verification method, counting window, historic eligibility, action and dependency below. Its requirement cell provides the reader-facing description and exact threshold. Tier selects border and qualitative rarity class. The following fields apply to all 60 unless a source row supplies a tighter rule.

| Field | Contract |
| --- | --- |
| Rule, timestamp and progress | Start at rule version 1. Progress is the source metric clamped for the progress bar to the threshold, with actual count available privately where authorized. Show remaining amount as `max(threshold − count, 0)`. Unknown is “Tracking unavailable”. Store UTC award commit separately from verified source occurrence. |
| Frequency and deduplication | One lifetime valid award per user and badge identity across version changes. The unique entitlement survives retry/version migration. Reinstatement after a reviewed correction updates that entitlement history. Requalification sends no second first-earned notice. |
| Public visibility | Private by default. Eligible earned badges can be featured only with explicit consent. Visitors see display name, tier, approved artwork and rule description. Earned date shares only when explicitly selected. No owner progress, raw evidence or activity timestamps. |
| Notification | After commit, write one private in-app notice or bundle it with same-event milestones through the existing outbox. Optional weekly opt-in summarizes, deduplicated by user/period. Disable with the user’s applicable preference. |
| Correction | Ordinary status changes and missed days never erase valid lifetime recognition by themselves. Revoke or reinstate with reviewed eligibility evidence, an append-only reason, role check and cache/featured invalidation. An abuse signal alone is not a finding. |
| Required per-badge tests | For its source and exact threshold, test threshold−1, threshold, threshold+1, duplicate source, parallel award, policy-blocked/unavailable render, private/public projection and eligible action. Check rule version, a single UTC award timestamp, rollback/retry and notice dedupe. Exercise the specialized test below as well. |

Tier and qualitative rarity are proposed labels, not measured ownership. B Bronze/Foundation/Common, S Silver/Intermediate/Uncommon, G Gold/Advanced/Rare, P Platinum/Expert/Epic, D Diamond/Elite/Elite, L Legendary/Exceptional/Exceptional. If percentages are approved later, publish only current valid awards divided by the period's defined eligible active population, with consent/minimum cohort, exact denominator, revision and “as of” date. No percentages from sample data. Chapter/outline silhouette, inner category glyph, posted rule and textual state stay discernible in both themes. See [artwork and UI rules](DESIGN_SYSTEM.md#advanced-achievement-visual-system).

## Source contracts

| Code | Verification and calculation | Historic eligibility, dependency and action | Specialized tests |
| --- | --- | --- | --- |
| BOOK | Count distinct first valid contributor/work entitlement under rights, published eligibility, attribution and duplicate review. Current portfolio uses fresh publication status. | Blocked by verified rights, canonical work identity and committed approval integration. Audit qualifying old work only after reviewed evidence and approved dry run. Contribute a Book → My Uploads. | Repeat approval, identical resubmission, different format, revised PDF, arbitrary actor, takedown vs invalidity. |
| OPEN | Count first authorized, server-accepted opens of distinct approved books. No client counters or title guessing. | Blocked by trusted per-user source. Existing history measures download starts. Start at cutover. Open an eligible book from the catalogue. | Same book/alias, cancelled preview, denied/private read, repeated refresh. |
| READCAT | Distinct supported categories of eligible books at qualifying open. Only credited snapshots count. | Requires OPEN plus stable category identity. Start at cutover; approved reconciliation only. Browse categories. | Renames, removed/private books, recategorization does not add second credit. |
| OPENMONTH | Distinct UTC months with ≥1 eligible OPEN event, lifetime from tracking start. | Requires OPEN and month projection. Verified server data only. Explore Library. | Boundaries, late event, month replay. |
| LESSON | Unique authenticated assessment-backed or otherwise approved completion of a stable lesson in the existing Learning Hubs. | Blocked by server verification. Browser-only progress is excluded. Resume Learning Hub. | Page visits and checkboxes do not count; revision/repeat equals one. |
| TOPIC / PATH | Distinct topic or versioned required learning-path set completed by verified LESSON, with verified PRACTICE where required. | Blocked by source and required-set contract. Verified evidence only after tracking starts. View topic or pathway. | Required element missing, elective substitution, re-version and repeat. |
| PRACTICE | Count distinct eligible correct server-verified programming exercises. Stable identity survives answer retries. | Blocked by capture and server acceptance contract. Existing question bank can be reused; old browser results excluded. Open Practice. | Incorrect answer, unsupported code, repeated attempts, revision policy. |
| PCAT / CODEPATH | Distinct programming topics or approved programming paths for which all required verified items are complete. | Requires PRACTICE and versioned syllabus. Cutover verified data only. View Practice topics or programming path. | Mixed topic, missing outcome, retired exercise. |
| COMM / REVIEW | Count retained eligible moderator-accepted items, REVIEW uses different published book IDs with an eligible review. | Requires approved meaningful-item rubric and committed eligibility. Unlike/delete/live status still governs public counts. No retro-credit from likes or raw counts. Community or Reader reviews. | Spam, duplicate/edit, removed review and review of unavailable book. |
| STREAK / ACTIVEDAYS | STREAK uses longest run over qualifying distinct UTC days; ACTIVEDAYS counts qualified days. | Requires verified OPEN/LESSON/PRACTICE plus the daily reducer from cutover. Login streak remains legacy. View private activity calendar. | Midnight, overlap, delayed event and seven-day replay, no earned erasure on routine break. |
| PYTHON / MATH / SOFTWARE / SYSTEMS / THEORY / FUNCTIONAL / DEVOPS | PATH constrained to the named approved subject identity. Level is about verified completion, not claimed expertise. | Blocked until the named catalogue tag has an approved versioned completion path and server evidence. Start at cutover. Open matching Learning Hub. | Missing path shows unavailable, unrelated completion excluded and path replacement idempotent. |
| CYCLE | One complete combination of distinct eligible OPEN + LESSON + PRACTICE on the same UTC day. Count by day. | All three verified sources from their common tracking start. Open private dashboard. | Cross-day mismatch and same type repeated cannot fill cycle. |
| BALANCED | Number of domains with at least five accepted OPEN, five LESSON and five PRACTICE events respectively. Maximum three. | Same three authoritative sources; verified cutover onward. Next incomplete activity from dashboard. | Domain ≥5 boundaries, no cross-credit. |
| SHARE | One milestone after at least one valid BOOK and at least one COMM contribution. | Both source gates and joint approved history. Open portfolio or Community. | Pending work and private/rejected Community items excluded. |
| SEASON | Distinct UTC quarters in latest four completed or current quarters with at least five active days per quarter. | Qualifying day projection only. Incomplete coverage is unavailable. View year activity. | Quarter boundary, rolling expiry, missing days, preserve already valid award. |
| LEGEND | Number of domains meeting 100 OPEN, 40 LESSON, 100 PRACTICE and 15 BOOK. Maximum four. | All verified sources and reviewed private evidence; history only per each source. Open milestone dashboard. | Thresholds within each domain; no substitution by legacy points or XP. |

## Book Contribution · 9

Base artwork silhouette: library shield. Each motif is independently identifiable.

| Stable ID | Display name | Tier | Threshold and requirement | Source | Custom SVG motif |
| --- | --- | --- | --- | --- | --- |
| `contrib.first` | First Contributor | B | 1 eligible approved unique books (work identities) | BOOK | open volume |
| `contrib.collector` | Book Collector | B | 5 eligible approved unique books (work identities) | BOOK | stack and bookmark |
| `contrib.builder` | Library Builder | S | 15 eligible approved unique books (work identities) | BOOK | three shelves |
| `contrib.provider` | Knowledge Provider | S | 30 eligible approved unique books (work identities) | BOOK | open pages and ray |
| `contrib.ambassador` | Book Ambassador | G | 50 eligible approved unique books (work identities) | BOOK | book and pennant |
| `contrib.champion` | Knowledge Champion | G | 100 eligible approved unique books (work identities) | BOOK | book and cup |
| `contrib.elite` | Elite Contributor | P | 250 eligible approved unique books (work identities) | BOOK | double arch shelf |
| `contrib.architect` | Library Architect | D | 500 eligible approved unique books (work identities) | BOOK | library facade |
| `contrib.legend` | Knowledge Legend | L | 1000 eligible approved unique books (work identities) | BOOK | crowned library |

## Reading and Exploration · 8

Base artwork silhouette: folded leaf. Each motif is independently identifiable.

| Stable ID | Display name | Tier | Threshold and requirement | Source | Custom SVG motif |
| --- | --- | --- | --- | --- | --- |
| `read.first` | First Steps | B | 1 distinct authorized eligible book opens | OPEN | single leaf |
| `read.explorer` | Book Explorer | B | 5 distinct authorized eligible book opens | OPEN | book and compass |
| `read.seeker` | Knowledge Seeker | S | 15 distinct authorized eligible book opens | OPEN | magnifier and page |
| `read.advanced` | Advanced Reader | G | 40 distinct authorized eligible book opens | OPEN | open book and lantern |
| `read.veteran` | Library Veteran | P | 100 distinct authorized eligible book opens | OPEN | stack and wreath |
| `read.cross_subject` | Cross-Subject Explorer | S | 3 distinct approved catalogue subjects discovered | READCAT | three path spokes |
| `read.subject_discovery` | Subject Discovery | G | 6 distinct approved catalogue subjects discovered | READCAT | six-point compass |
| `read.long_term` | Long-term Learning Explorer | D | 12 distinct qualified UTC months with an eligible open | OPENMONTH | calendar and bookmark |

## Learning and Education · 8

Base artwork silhouette: cap medallion. Each motif is independently identifiable.

| Stable ID | Display name | Tier | Threshold and requirement | Source | Custom SVG motif |
| --- | --- | --- | --- | --- | --- |
| `learn.first` | First Verified Lesson | B | 1 distinct verified lesson completions | LESSON | cap and single line |
| `learn.stride` | Learning Stride | B | 5 distinct verified lesson completions | LESSON | ascending steps |
| `learn.builder` | Lesson Builder | S | 15 distinct verified lesson completions | LESSON | three ruled panels |
| `learn.scholar` | Curious Scholar | G | 40 distinct verified lesson completions | LESSON | scroll and star |
| `learn.first_topic` | Topic Graduate | S | 1 distinct verified topic completions | TOPIC | cap and ring |
| `learn.topic_collector` | Topic Navigator | G | 4 distinct verified topic completions | TOPIC | four connected rings |
| `learn.first_path` | Path Graduate | P | 1 distinct verified learning-path completions | PATH | cap and route |
| `learn.paths` | Lifelong Scholar | D | 3 distinct verified learning-path completions | PATH | three routes and diploma |

## Programming and Practice · 8

Base artwork silhouette: hexagonal terminal. Each motif is independently identifiable.

| Stable ID | Display name | Tier | Threshold and requirement | Source | Custom SVG motif |
| --- | --- | --- | --- | --- | --- |
| `practice.first` | First Verified Exercise | B | 1 distinct eligible programming exercises completed correctly | PRACTICE | brackets and dot |
| `practice.five` | Practice Starter | B | 5 distinct eligible programming exercises completed correctly | PRACTICE | code and small cog |
| `practice.twenty` | Problem Solver | S | 20 distinct eligible programming exercises completed correctly | PRACTICE | puzzle and brackets |
| `practice.fifty` | Reliable Problem Solver | G | 50 distinct eligible programming exercises completed correctly | PRACTICE | compass and check |
| `practice.hundred` | Practice Specialist | P | 100 distinct eligible programming exercises completed correctly | PRACTICE | terminal and wreath |
| `practice.topics` | Multi-topic Coder | G | 4 distinct practice topics completed | PCAT | four nodes around code |
| `practice.first_path` | Programming Path Finisher | P | 1 distinct verified programming-path completions | CODEPATH | terminal and route |
| `practice.paths` | Programming Scholar | D | 3 distinct verified programming-path completions | CODEPATH | three terminals and cap |

## Community Contribution · 6

Base artwork silhouette: speech seal. Each motif is independently identifiable.

| Stable ID | Display name | Tier | Threshold and requirement | Source | Custom SVG motif |
| --- | --- | --- | --- | --- | --- |
| `community.first` | First Useful Contribution | B | 1 moderated meaningful Community contributions | COMM | speech mark |
| `community.contributor` | Community Contributor | B | 3 moderated meaningful Community contributions | COMM | three linked bubbles |
| `community.helper` | Community Helper | S | 10 moderated meaningful Community contributions | COMM | hand and bubble |
| `community.guide` | Community Guide | G | 25 moderated meaningful Community contributions | COMM | compass and bubble |
| `community.builder` | Community Builder | P | 60 moderated meaningful Community contributions | COMM | several reader silhouettes |
| `community.reviewer` | Thoughtful Reviewer | G | 15 distinct moderated reviews on different books | REVIEW | star inside a page |

## Learning Streaks · 8

Base artwork silhouette: flame pennant. Each motif is independently identifiable.

| Stable ID | Display name | Tier | Threshold and requirement | Source | Custom SVG motif |
| --- | --- | --- | --- | --- | --- |
| `streak.spark` | Spark | B | 3 qualifying consecutive UTC days | STREAK | small ember |
| `streak.on_fire` | On Fire | B | 7 qualifying consecutive UTC days | STREAK | single flame |
| `streak.focused` | Focused | S | 14 qualifying consecutive UTC days | STREAK | flame and orbit |
| `streak.dedicated` | Dedicated | G | 30 qualifying consecutive UTC days | STREAK | flame and calendar |
| `streak.unstoppable` | Unstoppable | P | 60 qualifying consecutive UTC days | STREAK | twin flame |
| `streak.champion` | Streak Champion | P | 90 qualifying consecutive UTC days | STREAK | flame and cup |
| `streak.master` | Streak Master | D | 180 qualifying consecutive UTC days | STREAK | faceted flame |
| `streak.legend` | Streak Legend | L | 365 qualifying consecutive UTC days | STREAK | crowned flame |

## Subject Expertise · 7

Base artwork silhouette: academic crest. Each motif is independently identifiable.

| Stable ID | Display name | Tier | Threshold and requirement | Source | Custom SVG motif |
| --- | --- | --- | --- | --- | --- |
| `subject.python` | Python Path Scholar | G | 1 approved verified Python path completions | PYTHON | curved code bands |
| `subject.mathematics` | Mathematics Path Scholar | G | 1 approved verified Mathematics path completions | MATH | compass and curve |
| `subject.software` | Software Architecture Scholar | G | 1 approved verified Software Architecture path completions | SOFTWARE | layered architecture blocks |
| `subject.systems` | Operating Systems Scholar | G | 1 approved verified Operating Systems path completions | SYSTEMS | kernel and rings |
| `subject.theory` | Theoretical CS Scholar | G | 1 approved verified Theoretical CS path completions | THEORY | directed graph |
| `subject.functional` | Functional Programming Scholar | G | 1 approved verified Functional Programming path completions | FUNCTIONAL | function and arrow |
| `subject.devops` | DevOps Path Scholar | G | 1 approved verified DevOps path completions | DEVOPS | loop and gear |

## Special Achievements · 6

Base artwork silhouette: compass star. Each motif is independently identifiable.

| Stable ID | Display name | Tier | Threshold and requirement | Source | Custom SVG motif |
| --- | --- | --- | --- | --- | --- |
| `special.first_cycle` | First Learning Cycle | S | 1 complete learning cycles (one open, lesson and practice) | CYCLE | book cap and code |
| `special.active_days` | Steady Learner | G | 50 distinct qualifying UTC days | ACTIVEDAYS | calendar and wreath |
| `special.balanced` | Balanced Scholar | P | 3 verified domains (qualify reading, lesson and practice) | BALANCED | three balanced leaves |
| `special.shared_knowledge` | Knowledge Sharer | G | 1 verified sharing milestone (one approved contribution and one eligible Community item) | SHARE | book and speech bubble |
| `special.season` | Learning Through the Year | D | 4 qualifying UTC quarters in a rolling four-quarter window | SEASON | four seasons ring |
| `special.legend` | DocoDive Learning Legend | L | 4 qualified domains (reading, learning, practice and contribution) | LEGEND | crown with four panels |
