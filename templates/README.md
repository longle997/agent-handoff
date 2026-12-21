# Copyable templates

Use the same brief and resume note in a tracker, approved Markdown task file or current conversation. Copy only the section you need. The [standing instructions](../standing-instructions.md) govern task coordination. Keep private evidence in its authorized location. The [setup guide](../BOT-SETUP.md) links to the machine-readable profile and policy.

[Issue description](#issue-description) · [Example issue](#example-issue) · [Resume note](#resume-note) · [Verification](#verification)

[Setup manifest](#setup-manifest) · [Knowledge index](#knowledge-index) · [Capability matrix](#capability-matrix) · [Binding example](#coordination-binding) · [Health report](#health-report) · [Readiness report](#readiness-report) · [Pilot log](#pilot-log)

## Issue description

Adapted from [Anthropic’s AI-native SDLC playbook](https://claude.com/resources/articles/the-ai-native-sdlc-playbook). Review one section at a time. Spec owns the acceptance criteria (ACs). Give each independent outcome a stable ID. Include the primary journey, material edge cases and visible UI behavior where relevant. Use as many rows as needed. Reference each ID in Plan and verification. Carry Intent questions into Spec to show how each was resolved. Keep named blockers out of implementation until resolved. Put detailed engineering evidence in the approved workflow records.

```markdown
## Intent

- **Problem** — [Who struggles today and why?]
- **Proposed outcome** — [What observable improvement matters?]
- **People and systems** — [Who and which product areas?]
- **Constraints** — [What must stay true or out of scope?]
- **Open questions** — [What decision is still needed, or none?]

## Spec

- **Concerns and decisions** — [Resolve each question or flag a conflict, owner and disposition.]
- **Requirements** — [What happens, including the important edge case?]
- **Design** — [How does it fit the product and applicable rules?]

### Acceptance criteria

| ID | When | Observable result |
| --- | --- | --- |
| AC-01 | [Starting condition and action] | [What the user or system can observe] |
| AC-02 | [Relevant boundary or failure case] | [Expected handling or preserved behavior] |
| AC-03 | [Relevant visual state and viewport, if applicable] | [Measurable layout or interaction outcome] |

## Plan

- **Files that change** — [Verified paths, or explicitly mark unknowns for discovery.]
- **Order of work** — [Up to three ordered changes.]
- **Risks** — [Main failure mode and mitigation, or none known.]
- **Proof** — AC-01 [Journey check] · AC-02 [Boundary check] · AC-03 [Rendered comparison]
```

## Example issue

Fictional itinerary example. The developer chose trip time during Spec review. Replace sample paths with inspected ones for a real task.

```markdown
## Intent

- **Problem** — Travelers lose track of today’s itinerary.
- **Proposed outcome** — Identify today at a glance.
- **People and systems** — Itinerary users.
- **Constraints** — Preserve selection and language.
- **Open questions** — Which time zone applies?

## Spec

- **Concerns and decisions** — Use the trip’s time zone.
- **Requirements** — Mark only today.
- **Design** — Localized day label.

### Acceptance criteria

| ID | When | Observable result |
| --- | --- | --- |
| AC-01 | Midnight between two trip days | The marker advances without changing selection. |
| AC-02 | Before or after the trip | No marker appears. |
| AC-03 | At 390px and 1280px widths | Labels fit without clipping or overlap. |

## Plan

- **Files that change** — `src/dayPicker.tsx` and `tests/dayPicker.test.tsx`.
- **Order of work** — Test boundaries, implement, inspect.
- **Risks** — Device time differs.
- **Proof** — AC-01 Simulate midnight across zones. · AC-02 Test both boundaries. · AC-03 Compare screenshots.
```

## Resume note

```markdown
**Done** — AC-01 and AC-02 passed. AC-03 verified at 1280px.

**Next** — Check AC-03 for clipping and overlap at 390px.

**Blocked** — [Optional blocker or one evidence link. Omit if unnecessary.]
```

## Verification

```markdown
Task • approved Spec and Plan revisions • tested revision/diff • reviewer • date

| AC ID | Surface, state and viewport | Expected | Observed | Test or before/after links | Result | Repair and recheck |
| --- | --- | --- | --- | --- | --- | --- |
| AC-01 | | | | | UNVERIFIED | |

Record each confirmed AC by ID. Repeat a row for each required state or viewport. Missing proof leaves that criterion unverified.

For UI changes summarize function, visual fit and consistency independently. List all affected, comparison-only and excluded surfaces. Record the reviewer’s actual findings and required owner acceptance. Identify any untested cases explicitly. Attach this evidence to the workflow’s existing review record where permitted.
```

## Setup manifest

```markdown
Project • host • root • revision • manifest version • requested outcome
Mode • selected capabilities and targets • current → proposed • unresolved choices • continuity limits

| ID | Exact command or action | Files or service and scope | Dependencies and version | Data, permission and cost | Verification and reversal | Decision reference |
| --- | --- | --- | --- | --- | --- | --- |
| A01 | | | | | | Pending |

Record approval for the exact revision and action IDs. For the selected SDLC, use its full required manifest as the authority. This table can point to it. Defer any unapproved dependent operation.
```

## Knowledge index

```markdown
Project / roots • inspected revision • last review • owner

| Task or domain | Required sections | Source and tests | Confidence | Open decision |
| --- | --- | --- | --- | --- |
| Product journey | | | | |
| Business rule | | | | |
| Interface and data | | | | |
| User interface | | | | |
| Development and validation | | | | |

For each rule, record expected behavior, one example, edge cases, current code reference and observed result. Label approved intent, source observation, runtime evidence, inference and unknown separately. Link the authoritative section instead of copying it.
```

## Capability matrix

```markdown
Project • host • task • branch and revision • timestamp • operator

| Capability | Allowed scope | Actual probe | Observed result | Evidence link | Status | Blocks or next action |
| --- | --- | --- | --- | --- | --- | --- |
| Instructions and persistence | | | | | UNVERIFIED | |
| Task status field, start and finish authority, closure and readback | | | | | UNVERIFIED | |
| Backlog read | | | | | UNVERIFIED | |
| Repository read | | | | | UNVERIFIED | |
| Branch delivery | | | | | UNVERIFIED | |
| Project knowledge | | | | | UNVERIFIED | |
| SDLC runtime | | | | | UNVERIFIED | |
| Marketplace binding or approved fallback | | | | | UNVERIFIED | |
| Test runner | | | | | UNVERIFIED | |
| Disposable data | | | | | UNVERIFIED | |
| Design read | | | | | UNVERIFIED | |
| Design edit | | | | | UNVERIFIED | |
| Browser capture | | | | | UNVERIFIED | |
| Image inspection | | | | | UNVERIFIED | |
| Independent review | | | | | UNVERIFIED | |
| Task checkpoint and cross-session recovery | | | | | UNVERIFIED | |
| External notification | | | | | UNVERIFIED | |
```

## Health report

```markdown
**Verdict** — HOLD, PARTIAL or CHECKS_MET, for the stated host, project, revision and requested action.

- **Verified** — checks actually observed and links.
- **Gap** — what is unverified or blocked and why it matters.
- **Next** — the smallest permitted action.

Keep private configuration details out of the task. A readiness result is neither approval nor a retrospective.
```

## Readiness report

```markdown
Project • task • host • scope flags • observed revision • timestamp

**Next allowed action** — state exactly what can proceed.

**Evidence** — link the capability matrix, approved setup scope, workflow revision and criterion results.

| Stage | Status | Gap and consequence | Owner | Next proof |
| --- | --- | --- | --- | --- |
| Discovery | | | | |
| Planning | | | | |
| Implementation | | | | |
| Verification and review | | | | |
| Delivery | | | | |
| Final tracker status and active label cleanup | | | | |
| Recovery | | | | |
| Unattended work | | | | |

**First decision needed** — recommendation, alternatives, consequence and evidence link. Leave blank when none.

**Do not claim** — name any untested host, permission, integration or result.
```

## Pilot log

```markdown
Task and goal • selected host • workflow pin • branch • approved plan revision

| Checkpoint | Actual result and evidence | Gaps and owner |
| --- | --- | --- |
| Task discovery and knowledge | | |
| Setup and task-record permissions | | |
| Baseline and scope | | |
| Plan approval | | |
| Authorized implementation | | |
| Task checkpoint and session recovery | | |
| Verification and independent review | | |
| Delivery decision and receipt if authorized | | |

List skipped steps. A dry run cannot qualify as a delivered pilot.
```

## Coordination binding

This incomplete example shows the fields Agent Handoff reads from **one existing binding**. Retain the workflow's other required fields including update provenance. Never use these placeholders as approval or create a separate registry.

```json
{
  "capability": "brainstorm",
  "host": "HOST_FROM_PROFILE",
  "host_version": "ACTUAL_VERSION",
  "environment": "ACTUAL_ENVIRONMENT",
  "root_scope": "/absolute/resolved/project",
  "status": "PENDING",
  "mode": "adapted",
  "source_url": "REVIEWED_ORIGIN",
  "revision": "IMMUTABLE_COMMIT",
  "license": "VERIFIED_LICENSE",
  "approval_ref": "PENDING",
  "smoke_evidence": "PENDING",
  "canonical_entry": ".agents/local/interview/SKILL.md",
  "content_identity": "ENTRY_SHA256",
  "dependency_entries": [".agents/local/interview/adapter.md"],
  "dependency_identities": {".agents/local/interview/adapter.md": "ADAPTER_SHA256"},
  "adapter_path": ".agents/local/interview/adapter.md",
  "allowed_operations": ["agent-handoff:brainstorm"],
  "denied_operations": ["write", "network", "execute"],
  "fallback": "builtin"
}
```

Use schema version 1 and a `bindings` array. Match the profile host, host version, environment and resolved project path exactly. Use a 40- or 64-character lowercase hexadecimal commit identity and lowercase SHA-256 digests of raw file bytes. List every dependency once. The Markdown adapter may be the canonical entry or a listed dependency. Use regular files under the approved runtime's `.agents/` directory, without symlinks. Limit each file to 4 MB and the self-contained adapter to 32 KiB.

Only set READY after smoke checks and an actual approval covering the named operation. For an improvement adapter use `debug` and `agent-handoff:improve`. Any matched fallback value other than `builtin` prevents automatic fallback. See [setup](../BOT-SETUP.md#optional-marketplace-assistance).
