# Role and access boundaries

## Proposed permissions for the two extensions

| Actor | Allowed after approval | Explicit boundary |
| --- | --- | --- |
| Guest | Browse eligible books and published free learning material. | No account attempts, private records, awards or hidden content. |
| Reader | Own authenticated assessment, practice, results, planner, progress, private rewards, receipt and preferences. Opt in to verified public recognition. | Deny foreign attempts and evidence. Public viewers receive only consented fields and eligible published portfolios. |
| Official Support | Existing grant-scoped support operations and learning-content escalation using ticket references. | No private learner history, protected question keys, question publication or reward ledger powers. |
| Admin Studio | Only separately granted author, reviewer, publisher, aggregate reader, integrity reviewer or correction operator rights. Each revision, export and correction checks object scope and records an attributable reason. | Existing Studio access does not confer these capabilities automatically. Never allow arbitrary award, XP or rank writes. |
| Owner | Approve policies and individual sensitive grants, rollout, corrections authority and release decisions. | Owner scope still uses explicit server checks, purpose limits and auditable protected actions. |

| Principal | Source boundary | Access evidenced by source |
| --- | --- | --- |
| Guest | Public Flask routes | Published discovery and public content according to route rules. |
| Reader | Reader session and relevant account guards in `app.py` and `account_routes.py` | Own settings and activity, existing contribution and community actions subject to handler checks. |
| Studio admin | `admin.security.identity` and `required` | Separate Studio user/token. Current verified user, active server-side Studio grant and a valid session are required. |
| Official Support | `team_workspace.register_team_workspace` and its role guard | Separate team user/token, current eligible identity and Support grant. Access to Support routes follows server guards and workflow checks. |
| Owner | `admin.security.owner_required` and owner checks in `team_workspace.py` | Owner-only protected operations are explicit server decisions. A UI label or public verified tick is insufficient. |

`TeamWorkspace` resolves eligibility, managed grants and applicable legacy access. A revoked explicit grant overrides legacy Studio membership. Account deletion protects active staff identities. `SupportOperations` authorizes revision, ticket and moderation actions at the service boundary. A Support escalation can enter an admin review flow. The staff render fixture uses a fixed test identity, so use real guard/service tests for allowed, wrong-role, expired and revoked scenarios.
