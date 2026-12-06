# Project-local UI/UX skills

| Skill | Reviewed source and scope | Project location |
| --- | --- | --- |
| UI/UX Pro Max 2.15.0 | Tagged source at `a38d04c3d5c298c851dbe5e6ee1965ee3de42cb5`. The reviewed search scripts and data run with Python's standard library. The upstream MIT notice is retained. [Official release](https://github.com/nextlevelbuilder/ui-ux-pro-max-skill/releases/tag/v2.15.0) | `.agents/skills/ui-ux-pro-max/` |
| Impeccable 4.11.1 | Universal release at `2fc5e14`. The reviewed installation includes the offline Markdown guides and Apache 2.0 notice. Its engine launcher can fetch an executable and the tool has optional report upload behavior, so this installation is limited to reading the guides. [Official release](https://github.com/pbakaus/impeccable/releases/tag/skill-v4.11.1) | `.agents/skills/impeccable/` |

Both entry points have Codex-readable frontmatter. The project directly verified the files and ran the UI/UX Pro Max search from its installed directory. Native Codex indexing and any reload requirements remain unverified. If the project skills are absent from the session catalog, read their verified `SKILL.md` and the directly relevant reference files from the worktree.

## Applying the skills

For proposed assessment and analytics screens, apply the same offline guidance to saved-answer feedback, preserved focus, small-screen question controls and chart alternatives. Keep those plans distinct from original board acceptance. Source navigation follows the [worktree-specific Graphify policy](PROJECT_STRUCTURE.md#worktree-scoped-architecture-indexing).

1. Inspect the current rendered component and its original approved board. Record differences before editing.
2. Use the narrowest relevant UI/UX search and Impeccable audit or critique guide. For example, the command below looks up modal focus, keyboard and touch behavior.
3. Apply applicable findings to existing components and tokens. Reference fidelity, accessibility, safe behavior and supported data govern the result. Record any documented exception and any unsupported reference feature.
4. Verify actual routes, interactions and viewport states in an isolated browser. Record the before/after evidence and remaining owner decisions in the visual ledger.

```powershell
python -B .agents/skills/ui-ux-pro-max/scripts/search.py 'mobile modal focus form on screen keyboard safe area scroll touch targets' --domain ux -n 6
```

For U17 and U03, the search highlighted modal focus and usable touch targets. The offline Impeccable review helped identify interference between preview controls and book metadata, and the need to keep the review submit action visible as the available viewport contracts. The existing palette, type, information architecture and supported actions govern the corrections.

Use local evidence and avoid exposing project files or records to third-party tools. Review and pin future skill updates separately before executing them. This setup adds no application dependency, production setting, startup hook or external service.

For icon and button work, query `icon button accessible label` in the local icons domain and inspect Impeccable's offline audit and critique guidance alongside the rendered controls. Check each control for semantic fit and a visible, reachable focus target. Apply the [permanent local mapping and button variants](DESIGN_SYSTEM.md#strict-icon--button-consistency) before considering an external asset. Record any legacy inconsistency in the board ledger.

For future slices, use the narrowest relevant query to improve composition, clear copy or interactive feedback. Inspect the actual page beside its approved board. Use comparable local browser runs for layout shifts, rendering speed and resource cost. Record measured limits and any security or accessibility tradeoff in the board ledger. [Permanent quality rules](DESIGN_SYSTEM.md#layout-clarity-engagement-and-performance)

## Advanced achievement and lifecycle planning

For future approval-ready sketches, use the reviewed local UI/UX Pro Max 2.15.0 UX query for compact control semantics, date navigation, labelled progress, visible keyboard focus and errors in confirmation flows. The local search for heatmap accessibility favored named native controls and a non-color activity equivalent. Use Impeccable 4.11.1 offline audit/critique to review decision load, smaller screens, focus, theme contrast and loading stability. Treat an unknown or inaccessible capability as an honest blocked state. Keep all Phosphor interface icons and locally approved badge artwork distinct. Compare source-backed frames with the original boards and separate future specifications. Automated hooks, external launchers and report uploads remain disabled. [Component spec](LAYOUT.md#advanced-engagement-screen-specifications)
