# Command reference

Run from the extracted kit directory. Use [bot setup](../BOT-SETUP.md) for project configuration, evidence and scope. Offline tools need only Python 3.9+ and the standard library. The optional GitHub-specific live issue commands require Git and an authenticated GitHub CLI for github.com. A connector-only agent can follow the [standing instructions](../standing-instructions.md) directly.

[Review setup](#review-setup) · [Task sources](#task-sources) · [Initialize](#initialize-a-private-profile) · [Inspect](#inspect-a-local-layout) · [Audit](#audit-one-stage) · [Doctor](#read-only-setup-check) · [Optional skills](#marketplace-assistance) · [Brief](#idea-conversation-helper) · [Status and resume](#recover-from-a-github-issue) · [Improve](#optional-improvement-review) · [Comment](#draft-and-review-a-comment)

## Review setup

Start with the [reusable prompt](../BOT-SETUP.md#connect-a-bot). These optional commands operate on a private directory for one project and host. Use a new path for fresh setup. Use an existing profile to reconfigure. Keep every input private and free of credentials.

```bash
APP=/path/to/project
PROFILE=/private/project-host
python3 -B tools/setup.py propose "$PROFILE" --project-root "$APP"
```

Discovery checks local Git metadata, common project instructions, knowledge and workflow paths and installed commands. It makes no network probes. The host can pass an authorized inventory such as `{"task_management":[{"provider":"jira","target":"TRIP"}]}` via `--inventory /private/inventory.json`. A single candidate can be proposed on first setup. Resolve competing choices with the owner. Existing choices take precedence on reconfiguration.

For fresh setup, adapt this example in an authorized private location. A current Git branch is proposed when detected. Set `branch` explicitly for a different base or local snapshot. Supply project-specific knowledge paths and the full workflow settings when using an external workflow.

```json
{
  "host": "Team assistant",
  "branch": "main",
  "workflow": {"name": "Agent Handoff"},
  "integrations": {
    "source_control": {"provider": "gitlab"},
    "task_management": {"provider": "jira", "target": "TRIP"},
    "browser": {"provider": "host-browser", "requirement": "task-dependent"},
    "design": {"provider": "figma", "requirement": "task-dependent"}
  },
  "ui": {"viewports": ["1280x720", "390x844"]}
}
```

For reconfiguration supply only the changed routes in `integrations` or the [task status mapping](#update-task-status), or both. For example, use `{"integrations":{"browser":{"requirement":"disabled"}}}` to disable browser use. Replacing a route clears its previous target. Include the new target where applicable. Leave unchanged routes out. Keep older profiles as they are. Once present, `integrations` takes precedence over legacy `services`. Changing source or task identity resets GitHub posting to disabled. No history is transferred.

```bash
SETTINGS=/private/choices.json
python3 -B tools/setup.py propose "$PROFILE" --project-root "$APP" --settings "$SETTINGS"
# Only after reviewing the changes and obtaining the exact decision
python3 -B tools/setup.py apply "$PROFILE" --project-root "$APP" --settings "$SETTINGS" --approved-id "$REVIEW_ID" --approval-ref "$DECISION"
python3 -B tools/setup.py doctor "$PROFILE" --project-root "$APP" --rev "$REV"
```

Use identical inputs for propose and apply, including inventory if supplied. A review ID detects changed inputs. It cannot authenticate approval. Fresh setup creates the profile and policy only. Reconfiguration replaces the reviewed profile after a drift check. Use one writer. Keep the actual decision in the approved location.

Doctor includes required routes. Use `--ui`, `--design`, `--changed src/Button.tsx`, `--notify`, `--need files` or `--resume` to check other scopes. Add `--runtime-root` when checking coordination bindings. For evidence, copy the returned `context` exactly into the [proof format](../templates/health-proof.json). Supply one probe for each UNVERIFIED key with status, UTC observation time and inspected evidence reference. Repeat with `--proof /private/proof.json`. ATTESTED means a matching PASS was supplied within 24 hours. Inspect it independently. Missing knowledge or a blocked route needs resolution before relying on it. Complete the separate stage checks for the actual task.

## Task sources

Use `python3 -B tools/brief.py --profile "$PROFILE"` with the [conversation example](#idea-conversation-helper). Adapt only the final prepare event to the selected destination. The result is always a preview.

| task_management.provider | Selected target | Prepare target |
| --- | --- | --- |
| github-issues | example/travel-demo | example/travel-demo#7 or example/travel-demo#new |
| jira, linear or another host connector | TRIP | TRIP#TRIP-7 or TRIP#new |
| gitlab | team/app | team/app#7 |
| local-markdown | Approved absolute directory | today.md |
| conversation | Empty | conversation |

The host maps the scoped key to its own native ID. Use native formatting if the service cannot preserve Markdown markers. Only GitHub has a bundled remote CLI adapter. Other services use the executing agent’s existing access. No connector is installed by choosing a name.

**Host example.** Read the actual task, every page of activity, linked changes and decisions. Use a private snapshot for offline review when needed. Copy `configuration` from Doctor. Map only verified handoffs to checkpoints and include later decisions in order. Mark partial reads incomplete. The helper has no remote access.

```json
{
  "provider": "jira", "configuration": "REPLACE_FROM_DOCTOR",
  "target": "TRIP#TRIP-7", "state": "open", "complete": true,
  "description": "Confirmed task brief",
  "activity": [
    {"checkpoint": {"done": "Added marker", "next": "Check mobile fit", "revision": "abc"}},
    {"decision": "Keep the selected day unchanged"}
  ]
}
```

```bash
python3 -B tools/tasks.py status "$PROFILE" --target 'TRIP#TRIP-7' --rev "$REV" --snapshot /private/snapshot.json
```

Snapshot resume always returns 2 until reconciled live by the agent. For a checkpoint preview replace status with draft and add `--input /private/note.json`. Check freshness, author, approvals, prior receipts and duplicates in the service. Publish through the authorized connector and re-read. Never treat an offline preview as a receipt.

**Local Markdown example.** Choose a separate existing directory and a simple filename. Use the final prepare result alone as `/private/input.json` for first creation. For a later checkpoint use an object like `{"done":"Added marker","next":"Check mobile fit","detail":"Awaiting test data","revision":"abc"}`. Replace the revision with the current one. Use temporary input only within authorized storage and keep the selected file as the single task record.

```bash
python3 -B tools/tasks.py draft "$PROFILE" --target today.md --rev "$REV" --input /private/input.json
# After exact approval of this addition and target
python3 -B tools/tasks.py save "$PROFILE" --target today.md --rev "$REV" --input /private/input.json --approved-id "$REVIEW_ID" --approval-ref "$DECISION"
python3 -B tools/tasks.py resume "$PROFILE" --target today.md --rev "$REV"
```

Save creates once or appends a reviewed note. It never replaces existing briefs. Reconcile edits, changed decisions, missing checkpoints, failed receipts and revision drift manually. Checkpoint hashes detect changes and cannot authenticate authors. Use a trusted single-writer directory. Conversation mode supports session previews only and cannot save or establish durable recovery.

## Coordinate optional task budgets

Use the existing [review setup](#review-setup) proposal/apply process with settings such as `{"resource_limits":{"max_minutes":60,"max_tokens":null,"max_image_inputs":null,"max_retries":3}}`. These are examples, not defaults or automatic permissions. Only supplied fields change; null clears a kit-defined limit. Legacy profiles without limits and v1.9 profiles remain valid. Stage/Doctor evidence checks verify coordination and capability evidence, not VM lifecycle, provider metering or actual enforcement. See [execution host and budget coordination](../BOT-SETUP.md#execution-host-and-budget-coordination).

## Configure source graph readiness

Use [reviewed setup](#review-setup) with `{"source_graph_check":"optional"}` to report graph availability, freshness and persistence with direct-source fallback. Use `required` only for explicit project policy requiring reusable graph access, or `unconfigured` to leave the additional checks inactive. Existing profiles remain compatible. The provider and scope stay in the engineering workflow's tool profile. Doctor attests evidence, never invokes Graphify or rebuilds an index; see [source graph readiness](../BOT-SETUP.md#source-graph-readiness).

## Initialize a private profile

Choose an approved new private directory with an existing parent.

```bash
python3 tools/operate.py init ../private-demo --template demo
```

Omit `--template demo` for a blank profile to complete manually. Use proposal mode above for guided setup. Initialization creates a profile and baseline policy and refuses overwrites. Keep .yaml files valid JSON with quoted keys and no comments or credentials.

## Inspect a local layout

Replace the two example paths with authorized local roots. The workflow home contains its own AGENTS.md and installed .agents folder. To inspect only the project, omit the runtime option.

```bash
python3 tools/operate.py inspect ../private-demo --project-root /path/to/project --runtime-root /path/to/workflow-home --skill implement-feature --ui
```

This checks readable files only. Verify installation, version and native execution separately. Runtime layout checks recognize AI SDLC Workflow v2.19, v2.20, v2.21 (superseded), v2.22, v2.23 and v2.24.

## Audit one stage

Use an approved output location. Substitute an actual revision and task identifier. In this illustrative example the revision is a fictional snapshot.

```bash
python3 tools/operate.py audit ../private-demo ../private-demo/issue7-plan.json --task issue-7 --rev abc1234 --stage plan --design --tracker
python3 tools/operate.py check ../private-demo ../private-demo/issue7-plan.json --task issue-7 --rev abc1234 --stage plan --design --tracker
```

Audit creates a blank sheet. Check should return 2 until populated. Include dated evidence for PASS or a gap and next action otherwise. Keep context unchanged and repeat arguments. Create a fresh sheet for changed scope, revision or stage.

For a v1.8 feature brief, add `--brief /private/approved.md` to both commands, or use `--brief -` to pipe the same approved Markdown without saving a second copy. Use the confirmed description with the original Spec table, excluding progress notes. At review, delivery and finish the sheet includes one required evidence row per AC. Reusing a sheet after changing the brief fails. Omit this option for work without a structured brief. For a host-managed tracker that changes Markdown, verify the same IDs directly in its native format.

See [stage and scope options](../BOT-SETUP.md#stage-checks). Optionally supply `--changed app/Header.tsx styles/main.css` on both commands. Likely UI paths add visual checks. Only supplied filenames are inspected. Use `--ui` for other visible changes, including data-driven layout changes.

| Exit | Meaning |
| --- | --- |
| 0 | Command succeeded. For a sheet, required entries are present. Inspect their truth, freshness and permissions manually. |
| 1 | File, configuration, context mismatch or unsafe input. Resolve before rechecking. |
| 2 | Missing proof, failed check, record drift or invalid command syntax. Read the message. |

## Read-only setup check

This section covers GitHub Issues with the pinned AI SDLC Workflow. For all other setups use [scoped Doctor](#review-setup). Replace paths and issue number with your actual project. Set the runtime path in the private profile before using a verified workflow home. The SHA must be the actual checkout head.

```bash
PROFILE=../private-demo
APP=/path/to/your/project
RUNTIME=/path/to/installed/workflow-home
REV=$(git -C "$APP" rev-parse HEAD)
python3 -B tools/issue_ops.py doctor "$PROFILE" --issue 7 --rev "$REV" --project-root "$APP" --runtime-root "$RUNTIME" --ui
```

Add `--resume` to require an existing checkpoint. Doctor uses GET requests and reports JSON. Verify origin, clean checkout, knowledge links and installed runtime. Preserve local work. Doctor checks selected Git blobs and the provider registry digest. The v2.20–v2.24 checks include all feature templates; v2.23+ includes the source-discovery protocol and v2.24 adds the two local Python helpers. Inspect adaptations and the full installation separately.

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

Run `python3 -B tools/brief.py --profile "$PROFILE"` for [intake](../standing-instructions.md#new-ideas). Feed one JSON object per line in the same process. The helper checks order, keeps drafts in memory and cannot authenticate replies or publish.

Use the exact field keys below for new drafts. Each text value occupies one line of up to 350 characters. The 150-word total includes field labels. Use “None” when there is no open question or known material risk. Never invent paths, decisions or successful tests. The helper checks structure. The agent verifies the facts, resolves blockers and gets real approvals.

In Spec, `acceptance` is a nonempty list. Give each criterion a stable ID such as `AC-01`, a `when` condition or action and an observable `result`. In Plan, `proof` maps those same IDs to planned checks. Missing, duplicated or extra IDs require correction. Keep IDs on unchanged criteria when revising the Spec. The helper checks structure and coverage. The developer reviews whether the examples are meaningful and complete.

The following synthetic exchange generates the [example issue](../templates/README.md#example-issue). In this example the developer resolved the time zone question before Spec confirmation.

```jsonl
{"action":"idea","text":"Highlight today"}
{"action":"brainstorm","decision":"Add a localized label without changing selection."}
{"action":"draft","section":"intent","fields":{"problem":"Travelers lose track of today’s itinerary.","outcome":"Identify today at a glance.","affected":"Itinerary users.","constraints":"Preserve selection and language.","questions":"Which time zone applies?"}}
{"action":"confirm","section":"intent","revision":1,"developer_reply":"message-01"}
{"action":"draft","section":"spec","fields":{"concerns":"Use the trip’s time zone.","requirements":"Mark only today.","design":"Localized day label.","acceptance":[{"id":"AC-01","when":"Midnight between two trip days","result":"The marker advances without changing selection."},{"id":"AC-02","when":"Before or after the trip","result":"No marker appears."},{"id":"AC-03","when":"At 390px and 1280px widths","result":"Labels fit without clipping or overlap."}]}}
{"action":"confirm","section":"spec","revision":2,"developer_reply":"message-02"}
{"action":"draft","section":"plan","fields":{"files":"`src/dayPicker.tsx` and `tests/dayPicker.test.tsx`.","order":"Test boundaries, implement, inspect.","risks":"Device time differs.","proof":{"AC-01":"Simulate midnight across zones.","AC-02":"Test both boundaries.","AC-03":"Compare screenshots."}}}
{"action":"confirm","section":"plan","revision":3,"developer_reply":"message-03"}
{"action":"prepare","target":"example/travel-demo#new","existing":""}
```

For replay of pre-v1.8 input only, add `--legacy` to accept the original `lines` events or single-string acceptance and proof fields. Use named fields and explicit ACs for new work. For an active legacy task, preserve its decisions and obtain approval for any material additions before changing the brief. Existing approved issues remain unchanged unless the developer authorizes an update.

Wait for a real reply to each revision. For existing GitHub issues use owner/repo#number and the latest body. Review owner-written sections manually. Publish the verified diff through the authorized connector.

## Optional improvement review

Only after a direct user request, the agent can investigate a reported failure. Optionally use this read-only helper to tally verified observations.

```bash
python3 -B tools/issue_ops.py improve "$PROFILE" --request "Investigate repeated UI corrections"
```

For an explicitly requested comparison, supply `--outcomes` with a [private sample](../templates/outcomes.json) of one to three issues, complete results and matching Doctor context. For other providers replace `issues` with `tasks` and `number` with the scoped `target`. Set `repo` to the configured repository. Inspect each evidence reference manually.

After an authorized correction, optionally add `--replay PASS PASS --evidence "Review record 7"`. Supply the previously failing case then the previously passing control. Use PASS, FAIL or UNVERIFIED. A failing control means regression. Otherwise unknowns are inconclusive. The helper summarizes supplied results without running tests or changing policy.

## Update task status

Configure this once per project and host using [reviewed setup](#review-setup). For an existing GitHub profile, the following settings are enough to propose the change. Replace the actor with the verified GitHub login. This example assumes the repository uses an existing `in progress` label and the approved finish action includes closing the issue as completed.

```json
{"task_status":{"mode":"github-labels","actor":"BOT_LOGIN","active":"in progress","done":"","close":true}}
```

- To keep issues open and use labels alone, choose an existing completion label such as `"done":"done"` and set `"close":false`. An optional done label can also accompany closure. Only the selected labels are changed. Confirm that any existing `issue.active_label` matches.
- For repositories with [GitHub issue statuses](https://docs.github.com/en/rest/issues/issues#update-an-issue), use `{"task_status":{"mode":"github-status","actor":"BOT_LOGIN"}}`. Setting Done closes the issue. The helper requires the native status to be available and verifies the result. It never switches to labels on failure.
- For a separate project field, use a scoped mapping such as `{"task_status":{"mode":"host","field":"Team board 2 / Status","active":"Doing","done":"Done"}}`. The authorized host resolves the exact project, item, field and option IDs, updates the field and re-reads it. Use this route for GitHub Projects and other trackers. The GitHub CLI helper does not edit board fields.
- To remove a mapping, propose `{"task_status":null}`. Changing task providers or targets clears the old mapping unless a replacement is explicitly supplied.

**Agent procedure.** Run the transition at the [start and finish boundaries](../standing-instructions.md#task-status-updates). The helper uses the authenticated GitHub CLI. The first call previews the exact actions. Reuse a valid existing status grant where allowed and supply its reference. Ask for a decision only if the current grant is insufficient. The review ID binds the issue, activity, profile, actor, event, revision and evidence. It grants no authority.

```bash
python3 -B tools/issue_ops.py transition "$PROFILE" --issue 7 --rev "$REV" --event start
# Only for a pending preview covered by the effective start approval
python3 -B tools/issue_ops.py transition "$PROFILE" --issue 7 --rev "$REV" --event start --approved-id "$START_ID" --approval-ref "$START_GRANT"

# After verifying the actual delivered revision and acceptance evidence
python3 -B tools/issue_ops.py transition "$PROFILE" --issue 7 --rev "$DELIVERED_REV" --event finish --evidence "$RECEIPT"
python3 -B tools/issue_ops.py transition "$PROFILE" --issue 7 --rev "$DELIVERED_REV" --event finish --evidence "$RECEIPT" --approved-id "$FINISH_ID" --approval-ref "$FINISH_GRANT"
```

Use full commit SHAs. Inspect the receipt independently. The CLI binds its reference but cannot evaluate acceptance. ALREADY_SYNCED requires no write. PREVIEW is unsent. VERIFIED requires a fresh read after each change. A failed step can leave partial changes. Inspect the live task and preview only the remaining actions. Never retry blindly. Use one writer. For a merge that already closed an issue as completed, verify the delivery and reconcile only the remaining labels. A changed issue timestamp can invalidate older checkpoints. Reconcile that activity on resume.

Use `operate.py audit` and `check` with `--stage finish` for the final evidence sheet. Keep Status, Resume diagnostics and Doctor read-only. The agent performs transitions separately.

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

`post` appends one comment. The separate `transition` command can change tracker status under its own grant. Delivery requires a same-repository PR matching the head and Stop 3 approval. Verify the permalink. Inspect GitHub before retrying. Duplicate detection covers identical structured content only.

## Optional local integrity comparison

For approved SDLC engineering files only, operate.py fingerprint and compare accept a private folder, a temporary comparison file, --task, --rev and --records followed by exact files. They compare digests and never stand in for issue history. These commands are optional and have no role in saving task progress.

## Dispatch an approved task

Use [autonomous setup](../BOT-SETUP.md#autonomous-setup) first. The normal profile and policy are private. The selector, tracker, approval source and runner belong to the host. Read the canonical task and decide priority using the [standing instructions](../standing-instructions.md#autonomous-execution). For Python 3.9+ hosts use trusted kit bytes and pass authorized private exports or invoke evaluate and reserve in memory. Do not put grants, telemetry or a duplicate task journal in the application repository.

```sh
python3 -B tools/dispatch.py claim "$PROFILE" "$GRANT" "$OBSERVED" "$BRIEF" "$PLAN"
python3 -B tools/dispatch.py claim "$PROFILE" "$GRANT" "$OBSERVED" "$BRIEF" "$PLAN" --reserve
```

The first command only checks consistency. The second records a reservation in the approved private profile. Use a separate event for each step and refresh observations first. See the complete [offline fixture](../validation/test_dispatch.py) and [shared validator](autonomy.py). The AI SDLC distribution contains the same validator, checked against the release manifest.

- GRANT is the approved task authorization exported by an independent trusted host. Bind actor, project, repository, base and base_revision, branch, task key, workflow_pin, configuration fingerprint (Doctor context), policy_ref, approval_ref, allowed actions, exact paths, risk, UI impact, AC IDs, required checks, brief SHA-256 and plan SHA-256. Hash the exact brief bytes and only the bytes between the plan marker lines, preserving line endings. BRIEF and PLAN are the actual confirmed Markdown inputs. Keep the three product confirmations, approved engineering plan and separate tracker/delivery permissions inspectable.
- OBSERVED is an independent live assessment including the current binding values, verified scope, Doctor evidence reference, active status, host writer ID, trigger (event, manual or separately authorized schedule), stage, event, stable event_ref, retries and all stage-specific proof. Inspect the source, current difference including renames, approvals, pending writes, selected checks and actual remote receipts. Never populate true flags without observing the corresponding evidence. Synthetic fixtures cannot authorize anything.
- A hold exits 2. A read-only eligible decision gives no permission. With --reserve retain the returned claim_ref for the same writer. Serialize claim, activate, build, each repair, commit, push, open_pr, report and finish. Reuse the live PR on later pushes. Resolve actual operations with the host and record intent before a side effect and verified outcome afterwards. Handoff never performs those external operations through dispatch.py. Check a fresh decision before each action. The result references proof for that snapshot and action only.
- Use resume with the same claim and a verified checkpoint. Changing writer requires previous_writer and independently confirmed previous_writer_stopped. If a repair reservation already incremented retries, reconcile that value with engineering state before any further reservation. After an externally verified merge use finish --reserve, then finish --release with the same tracker_action_ref, done_verified and done_receipt after actual readback. No release on unverified completion.
- The optional local ledger dispatch.json retains one active claim, event digests and completed task IDs. It uses an exclusive temporary lock and atomic replacement on a shared persistent filesystem. It has no time-based takeover and cannot serialize separate VM filesystems or guarantee exactly-once external writes. Use a trusted host coordinator with equivalent semantics for isolated workers. On an abandoned lock, cancellation, policy drift or ambiguous result, halt dispatch and reconcile with the operator before an approved recovery. Archive ledger data only under the approved retention policy after replay risk has passed.
