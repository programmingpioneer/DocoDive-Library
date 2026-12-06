# Repository structure

## Worktree-scoped architecture indexing

The analysis root is `D:\CodexData\worktrees\docodive-visual-phase-one\PioneerDocoDive`. Verify Git identity and resolved path before extracting. Record the Graphify version, current source manifest, output and cache roots. Build from readable code allowlists and current Git tracked plus relevant untracked files. Exclude removed paths and private, environment, backup, vendor and generated files. Use isolated local extraction, inspect source for templates and dynamic behavior, and recheck hashes and Git deltas before using results. Rebuild after meaningful architecture edits. A failed or stale graph cannot override present source and tests.

## Source map

| Location | Responsibilities and edit notes |
| --- | --- |
| `app.py`, root Python modules | WSGI entrypoint, reader routes and reusable account, storage and presentation helpers. Trace callers before moving shared code. |
| `admin/` | Admin blueprint, staff authorization, directories, charts, work queues and official-account actions. Role policy spans this package and `team_workspace.py`. |
| `learning_catalog/`, `learning_content.py`, `learning_tracks.py` | Subject content, course metadata and practice content used by public and signed-in learners. |
| `templates/user/`, `templates/admin/`, `templates/team/`, `templates/shared/` | Public and reader pages, Admin Studio, Official Support and shared components. Some Support workflow templates are also rendered under the Admin blueprint. |
| `static/css/`, `static/js/`, `static/vendor/` | Project styles, behavior and locally bundled dependencies. Follow CSS load order and the actual theme selector before editing shared rules. |
| `migrations/`, `db_indexes.sql` | Versioned SQL, historical aggregate SQL and optional indexes. The migration runner named in older documents is absent in this worktree. Running any SQL requires a separately verified database target and approval. |
| `tests/`, `scripts/`, `tools/` | Regression checks and targeted inspection or fixture utilities. Read script options and isolation boundaries before invocation. |
| `docs/` | Canonical specification, design evidence, historical reports and current execution memory. |

Keep local interpreters, private settings, evidence exports, captured screens and backups outside Git unless explicitly reviewed for inclusion. Keep changes in the current structure. A future move of a shared component should preserve its existing includes and paths through a tested compatibility change.
