# Command reference

Run from the extracted kit directory. Use [bot setup](../BOT-SETUP.md) for project configuration, evidence and scope. Offline tools need only Python 3.9+ and the standard library. Live issue commands require Git and an authenticated GitHub CLI for github.com. A connector-only agent can follow the [standing instructions](../standing-instructions.md) directly.

[Initialize](#initialize-a-private-profile) · [Inspect](#inspect-a-local-layout) · [Audit](#audit-one-stage) · [Doctor](#read-only-setup-check) · [Optional skills](#marketplace-assistance) · [Brief](#idea-conversation-helper) · [Status and resume](#recover-from-a-github-issue) · [Improve](#optional-improvement-review) · [Comment](#draft-and-review-a-comment)

## Initialize a private profile

Choose an approved new private directory with an existing parent.

```bash
python3 tools/operate.py init ../private-demo --template demo
```

Omit `--template demo` for a blank profile. Initialization creates a profile and baseline policy and refuses overwrites. Keep .yaml files valid JSON with quoted keys and no comments or credentials.

## Inspect a local layout

Replace the two example paths with authorized local roots. The workflow home contains its own AGENTS.md and installed .agents folder. To inspect only the project, omit the runtime option.

```bash
python3 tools/operate.py inspect ../private-demo --project-root /path/to/project --runtime-root /path/to/workflow-home --skill implement-feature --ui
```

This checks readable files only. Verify installation, version and native execution separately. Runtime layout checks support AI SDLC Workflow v2.19 and v2.20.

## Audit one stage

Use an approved output location. Substitute an actual revision and task identifier. In this illustrative example the revision is a fictional snapshot.

```bash
python3 tools/operate.py audit ../private-demo ../private-demo/issue7-plan.json --task issue-7 --rev abc1234 --stage plan --design --tracker
python3 tools/operate.py check ../private-demo ../private-demo/issue7-plan.json --task issue-7 --rev abc1234 --stage plan --design --tracker
```

Audit creates a blank sheet. Check should return 2 until populated. Include dated evidence for PASS or a gap and next action otherwise. Keep context unchanged and repeat arguments. Create a fresh sheet for changed scope, revision or stage.

See [stage and scope options](../BOT-SETUP.md#stage-checks). Optionally supply `--changed app/Header.tsx styles/main.css` on both commands. Likely UI paths add visual checks. Only supplied filenames are inspected. Use `--ui` for other visible changes, including data-driven layout changes.

| Exit | Meaning |
| --- | --- |
| 0 | Command succeeded. For a sheet, required entries are present. Inspect their truth, freshness and permissions manually. |
| 1 | File, configuration, context mismatch or unsafe input. Resolve before rechecking. |
| 2 | Missing proof, failed check, record drift or invalid command syntax. Read the message. |

## Read-only setup check

Run from the extracted kit directory. Replace paths and issue number with your actual project. Set the runtime path in the private profile before using a verified workflow home. The SHA must be the actual checkout head.

```bash
PROFILE=../private-demo
APP=/path/to/your/project
RUNTIME=/path/to/installed/workflow-home
REV=$(git -C "$APP" rev-parse HEAD)
python3 -B tools/issue_ops.py doctor "$PROFILE" --issue 7 --rev "$REV" --project-root "$APP" --runtime-root "$RUNTIME" --ui
```

Add `--resume` to require an existing checkpoint. Doctor uses GET requests and reports JSON. Verify origin, clean checkout, knowledge links and installed runtime. Preserve local work. Doctor checks selected Git blobs and the provider registry digest. The v2.20 check includes all feature templates. Inspect adaptations and the full installation separately.

Copy the returned context into a private [proof sheet](../templates/health-proof.json). Supply time-zone-aware observations, status and verifiable proof for each [probe](../BOT-SETUP.md#setup-doctor), including the selected provider or approved fallback.

```bash
python3 -B tools/issue_ops.py doctor "$PROFILE" --issue 7 --rev "$REV" --project-root "$APP" --runtime-root "$RUNTIME" --ui --proof /private/current-proofs.json
```

CHECKS_MET exits 0. HOLD and PARTIAL exit 2. A command or input error needs investigation. Read the observations as well as the verdict.

## Marketplace assistance

Use [the private profile settings](../BOT-SETUP.md#optional-marketplace-assistance) and the root variables from the [Doctor example](#read-only-setup-check). These commands run independently. The first checks routes offline without a GitHub issue. The second starts an interactive idea session. Use the third only after an explicit process review request.

```bash
python3 -B tools/issue_ops.py doctor "$PROFILE" --coordination-only --project-root "$APP" --runtime-root "$RUNTIME"

python3 -B tools/brief.py --profile "$PROFILE" --assist --project-root "$APP" --runtime-root "$RUNTIME"

python3 -B tools/issue_ops.py improve "$PROFILE" --request "Investigate repeated UI corrections" --assist --project-root "$APP" --runtime-root "$RUNTIME"
```

Keep `--profile` on configured idea sessions. Omit `--assist` for routine work. A required route is always checked. The offline Doctor reports both policies without returning instruction text. CHECKS_MET covers routing only, PARTIAL indicates a fallback and HOLD flags a blocked route.

The first idea response or requested investigation contains private `assistance` data.

| Route | Agent action |
| --- | --- |
| BUILTIN | Use the existing procedure. |
| ADAPTED | Check the approval and actual host. Apply the returned Markdown privately within `limits`, then reconcile `expected_output` against the evidence. |
| FALLBACK | Report the reason and use the permitted built-in procedure. |
| BLOCKED | Pause the affected activity. Resolve the missing permission, conflicting bindings or stale evidence. |

The CLI verifies local identities and supplies guidance to the agent. It never launches a plugin, executes provider code, authenticates the owner or makes a model call. Report actual adapted use only after the agent applies the guidance. Keep ordinary replay and sample reporting separate from investigation.

## Idea conversation helper

Run `python3 -B tools/brief.py` for [intake](../standing-instructions.md#new-ideas). Feed one JSON object per line in the same process. The helper checks order, keeps drafts in memory and cannot authenticate replies or publish.

Use the exact field keys below for new drafts. Values are single lines, up to 350 characters each. The 150-word total includes field labels. Use “None” when there is no open question or known material risk. Never invent paths, decisions or successful tests. The helper checks structure. The agent verifies the facts, resolves blockers and gets real approvals.

The following synthetic exchange generates the [example issue](../templates/README.md#example-issue). In this example the developer resolved the time zone question before Spec confirmation.

```jsonl
{"action":"idea","text":"Highlight today"}
{"action":"brainstorm","decision":"Add a localized label without changing selection."}
{"action":"draft","section":"intent","fields":{"problem":"Travelers scroll to find today on long trips.","outcome":"Spot today immediately without losing the selected day.","affected":"Travelers using the itinerary day picker.","constraints":"Preserve navigation and existing language settings.","questions":"Which time zone defines today?"}}
{"action":"confirm","section":"intent","revision":1,"developer_reply":"message-01"}
{"action":"draft","section":"spec","fields":{"concerns":"Use the trip time zone, even when the device differs.","requirements":"Hide the marker outside the trip.","design":"Show a localized label beside today’s date.","acceptance":"At trip midnight the label moves. Selection stays unchanged."}}
{"action":"confirm","section":"spec","revision":2,"developer_reply":"message-02"}
{"action":"draft","section":"plan","fields":{"files":"`src/dayPicker.tsx` and `tests/dayPicker.test.tsx`.","order":"Test the boundary → update the picker → inspect the layout.","risks":"Device time could mark the wrong day.","proof":"Test differing time zones and compare narrow and wide layouts."}}
{"action":"confirm","section":"plan","revision":3,"developer_reply":"message-03"}
{"action":"prepare","target":"owner/repo#new","existing":""}
```

Legacy `lines` events remain supported for existing integrations. To switch formats, restart at Intent and reconfirm dependent drafts. Existing approved issues remain unchanged unless the developer authorizes an update.

Wait for a real reply to each revision. For existing issues use owner/repo#number and the latest body. Review owner-written sections manually. Publish the verified diff through the authorized connector.

## Optional improvement review

Only after a direct user request, the agent can investigate a reported failure. Optionally use this read-only helper to tally verified observations.

```bash
python3 -B tools/issue_ops.py improve "$PROFILE" --request "Investigate repeated UI corrections"
```

For an explicitly requested comparison, supply `--outcomes` with a [private sample](../templates/outcomes.json) of one to three issues, complete results and matching Doctor context.

After an authorized correction, optionally add `--replay PASS PASS --evidence "Review record 7"`. Supply the previously failing case then the previously passing control. Use PASS, FAIL or UNVERIFIED. A failing control means regression. Otherwise unknowns are inconclusive. The helper summarizes supplied results without running tests or changing policy.

## Recover from a GitHub issue

Use the profile and revision from the [read-only setup example](#read-only-setup-check). Both commands are read-only.

```bash
python3 -B tools/issue_ops.py status "$PROFILE" --issue 7 --rev "$REV"
python3 -B tools/issue_ops.py resume "$PROFILE" --issue 7 --rev "$REV"
```

- **status** reports the issue state, last structured checkpoint and any drift. It also works on closed or locked issues. Exit 0 means the status was read.
- **resume** expects an open, unlocked issue. Missing checkpoints, offline snapshots or drift return 2 for reconciliation. A matching checkpoint still requires [live recovery](../standing-instructions.md#pause-and-resume) before engineering continues.
- **Find the task** by replacing `--issue 7` with `--active-label "in progress"` or setting `issue.active_label` in the private profile. Use an existing project label. Zero or multiple open issues require an explicit number. Snapshots always require a number.

Read all human decisions, linked PRs and SDLC records. The helper checks only structured comments using a hidden marker, previous ID, revision, target and digest. Preserve the marker. Reconcile manual comments directly. A digest cannot authenticate consent or prove a complete history. GitHub comments have no atomic lock across writers.

## Draft and review a comment

Use --summary and --next-action for Done and Next. Add --evidence only for a blocker, a useful link or the required delivery PR. The following example is illustrative. Replace the sample assertions with actual findings. Draft performs reads only.

```bash
python3 -B tools/issue_ops.py draft "$PROFILE" --issue 7 --rev "$REV" --phase blocked --summary "Scope reviewed" --evidence "Distance definition undecided" --next-action "Confirm road or straight-line distance"
```

For agent connectors that lack gh, read every page through the connector. A read-only offline simulation accepts --snapshot with a JSON object containing issue and comments from the GitHub REST format. Supply the entire issue response and a flat array of all comments. Snapshots cannot establish live readiness, produce a usable review ID or post.

## Explicitly approved post only

The blank profile disables posts. The demo allows delivery only and has no trusted authors. Follow the [tracker policy](../BOT-SETUP.md#tracker-policy). Replace `draft` with `post` and add `--approved-id` with the live review ID and `--approval-ref` with the verified decision reference. IDs cannot authenticate consent.

Only `post` writes remotely, appending one comment. Delivery requires a same-repository PR matching the head and Stop 3 approval. Verify the permalink. Inspect GitHub before retrying. Duplicate detection covers identical structured content only.

## Optional local integrity comparison

For approved SDLC engineering files only, operate.py fingerprint and compare accept a private folder, a temporary comparison file, --task, --rev and --records followed by exact files. They compare digests and never stand in for issue history. These commands are optional and have no role in saving task progress.
