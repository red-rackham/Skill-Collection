# HTML report structure

The report is a single self-contained HTML file. Start from `assets/template.html`; it
already contains the styles, the sidebar navigation, the Mermaid bootstrap and the
placeholder that `scripts/build_report.py` replaces with the vendored Mermaid bundle.

## Sections (in order)

Each section is a `<section id="...">` with an `<h2>`. The build script checks that the
**required** ids exist. Keep the sidebar nav in sync with the sections you include.

| id | Required | Content |
|---|---|---|
| `summary` | yes | Header facts table (repo, branch, commit, date, scope, lenses, tools run / not available) and a **TL;DR**: 3–6 bullets — what it is, how it's built and deployed, the top 1–3 findings, overall impression. |
| `context` | yes | C4 context diagram + short prose: users/actors, external systems, trust boundaries. |
| `containers` | yes | C4 container diagram + a table: container, tech, entry point (`path:line`), responsibility, talks to. |
| `components` | no | C4 component diagram for the 1–2 most important containers only, if it adds clarity. Skip for small repos. |
| `repo-map` | yes | Directory table (path → purpose → which container), the **entry points**, the **"read these first" list** (≈10 files, ordered, each with one line on why), key abstractions/patterns and naming conventions. |
| `flows` | yes | One sub-section per key flow (1–2): a Mermaid sequence diagram + a numbered hop list with `path:line` at each hop. |
| `run` | yes | Build / run / test / deploy: how to run locally (as documented — not verified by running), test layout and how tests are invoked, CI pipeline stages, artifacts (images, charts), deployment targets, configuration and how secrets are injected. Mark anything inferred. |
| `lens-onboarding` | if lens selected | How to make a typical change end to end, conventions, gotchas, where tests for X go. |
| `lens-security` | if lens selected | Trust boundaries, authn/authz model, input handling, secrets, dependency posture, supply chain. Summary + pointer to findings. |
| `lens-ops` | if lens selected | Build→ship→run chain, runtime config, health/readiness, observability, scaling, failure modes, backup/restore. |
| `lens-evaluation` | if lens selected | Verdict (adopt / adopt with conditions / don't adopt), reasons, scorecard (see lenses.md). |
| `findings` | yes | Findings table (see below). If there are none for a lens, say so explicitly. |
| `questions` | yes | Open questions: things the code can't answer (intent, ops context, missing docs). Each says who could answer it, if obvious. |
| `glossary` | no | Domain terms and abbreviations used in the code, if non-obvious. |

## Findings

Every finding has:

- **ID**: `F-01`, `F-02`, … (stable, so the user and the notes can refer to them)
- **Severity**: High / Medium / Low / Info
- **Lens**: Security / Ops / Onboarding / Evaluation / General
- **Title**: one line
- **Location**: `path:line` (or file/dir)
- **Why it matters**: the concrete consequence, not a generic statement
- **Suggested next step**: what to check or change

Severity scale. Rate by realistic impact in *this* system, not by category:

| Severity | Meaning | Examples |
|---|---|---|
| High | Likely exploitable, data loss, or blocks safe operation. Act before production use. | Hard-coded credential that is live, missing authz on a tenant-scoped endpoint, SQL built from request input, no way to configure secrets except baking into the image |
| Medium | Real weakness with preconditions, or a significant ops/maintainability risk. | Outdated dependency with a known CVE in a reachable path, container runs as root, no readiness probe, critical logic without tests |
| Low | Hygiene; worth fixing when touching the area. | Debug flag defaults to on in a dev settings file, inconsistent error handling, pinned-by-tag base image |
| Info | Observation, no direct risk; useful context. | Unusual-but-fine pattern, dead code, a TODO that explains intent |

Sort the table High → Info. Redact secret values (show only the first 4 characters and
the location). Use the CSS classes in the template for severity badges:
`<span class="sev sev-high">High</span>` (also `sev-medium`, `sev-low`, `sev-info`).

Mark findings you are unsure about with "(needs verification)" in the title rather than
dropping them or overstating them.

## Writing style

- Lead with the conclusion; evidence follows.
- Tables for inventories, prose for explanations, diagrams for structure.
- Code references as `<code class="ref">path/to/file.py:42</code>`. Paths relative to the
  repo root.
- Short code excerpts in `<pre><code>` only where the exact lines matter (a flow hop,
  a finding). Escape `<`, `>`, `&` in excerpts.
- Write "inferred" (`<span class="inferred">inferred</span>`) next to claims not
  backed by a specific file.
