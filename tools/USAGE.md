# Command reference

Run from the extracted kit directory. Use [bot setup](../BOT-SETUP.md) for project configuration, evidence and scope. Offline tools need only Python 3.9+ and the standard library. Live issue commands require Git and an authenticated GitHub CLI for github.com. A connector-only agent can follow the [standing instructions](../standing-instructions.md) directly.

[Initialize](#initialize-a-private-profile) · [Inspect](#inspect-a-local-layout) · [Audit](#audit-one-stage) · [Doctor](#read-only-setup-check) · [Brief](#idea-conversation-helper) · [Resume](#recover-from-a-github-issue) · [Comment](#draft-and-review-a-comment)

## Initialize a private profile

Local setup uses Python 3.9 or later and the standard library. From the extracted top-level folder, run one of the following after authorizing the new private directory. Replace the path with a new, owner-only location whose parent exists.

```bash
python3 tools/operate.py init ../private-demo --template demo
```

For a blank project use `python3 tools/operate.py init ../private-new-project`. The helper refuses to overwrite an existing folder. It writes a proposed profile and baseline policy only. The .yaml files use the JSON subset of YAML so Python can read them without a package install. Keep quoted keys, double-quoted strings and JSON booleans when editing. Avoid YAML comments, shortcuts and unquoted fields. No credentials belong here.

## Inspect a local layout

Replace the two example paths with authorized local roots. The workflow home contains its own AGENTS.md and installed .agents folder. To inspect only the project, omit the runtime option.

```bash
python3 tools/operate.py inspect ../private-demo --project-root /path/to/project --runtime-root /path/to/workflow-home --skill implement-feature --ui
```

This read-only check looks for nonempty readable files within the supplied roots. Its optional runtime layout check supports the selected v2.19 distribution. Check other workflow layouts manually. Presence cannot prove correct installation, revision or native skill execution.

## Audit one stage

Use an approved output location. Substitute an actual revision and task identifier. In this illustrative example the revision is a fictional snapshot.

```bash
python3 tools/operate.py audit ../private-demo ../private-demo/issue7-plan.json --task issue-7 --rev abc1234 --stage plan --design --tracker
python3 tools/operate.py check ../private-demo ../private-demo/issue7-plan.json --task issue-7 --rev abc1234 --stage plan --design --tracker
```

The first command creates a blank evidence sheet. An immediate check should return **2**. Record actual results in each row. For each PASS include a dated reference to proof. For other statuses include the gap and next action. Keep the generated context unchanged. Recheck using the same arguments. Use new filenames when changing stages or scope.

Stages are `plan`, `build`, `review`, `deliver`, `resume` and `unattended`. Use `--ui` for visual work, `--design` for an external reference, `--tracker` for issue-driven work and `--notify` for external contact. Design implies UI. These selectors control the requested checklist. The helper cannot infer omitted requirements.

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

Use --resume when an existing checkpoint is expected. Use --ui for visual scope. The command uses GET requests, never posts, and prints JSON. A missing installation, unclean checkout, changed issue or unsupported runtime can require manual investigation. A first-time task can be open without a checkpoint. A resumption needs an existing checkpoint. This command checks current readiness only. It takes no task-outcome input.

The local project check expects a matching GitHub origin, current head and clean working tree. It checks the configured index link and relative Markdown entries. Resolve working tree differences without discarding work. The v2.19 runtime check compares Git blob IDs for the feature workflow, linked execution, governance, knowledge and task record files, plus visual assurance for UI. Check the entire installed workflow separately. Line ending differences or approved customizations may require manual review.

For further verification, use the output’s context object in a private copy of [the evidence template](../templates/health-proof.json). Fill observed using a timezone-aware timestamp, status using PASS only where verified and proof with a reference an independent reviewer can inspect. Use the [probe descriptions](../BOT-SETUP.md#setup-doctor). Never assume that a supplied value authenticates itself.

```bash
python3 -B tools/issue_ops.py doctor "$PROFILE" --issue 7 --rev "$REV" --project-root "$APP" --runtime-root "$RUNTIME" --ui --proof /private/current-proofs.json
```

CHECKS_MET exits 0. HOLD and PARTIAL exit 2. A command or input error needs investigation. Read the observations as well as the verdict.

## Idea conversation helper

The agent can follow the [conversation guide](../standing-instructions.md#new-ideas) directly. The optional Python helper guards stage order. Run `python3 -B tools/brief.py` in one session. Feed one JSON object per line. Use only real developer replies in actual use. The helper never authenticates an approval, saves a draft or publishes an issue. Close the process to discard state.

Illustrative exchange with synthetic reply IDs

```jsonl
{"action":"idea","text":"Highlight today"}
{"action":"brainstorm","decision":"Developer chose a short label in the day picker"}
{"action":"draft","section":"intent","lines":["Help travelers locate today quickly."]}
{"action":"confirm","section":"intent","revision":1,"developer_reply":"message-01"}
{"action":"draft","section":"spec","lines":["Mark today in the trip time zone.","Preserve selection."]}
{"action":"confirm","section":"spec","revision":2,"developer_reply":"message-02"}
{"action":"draft","section":"plan","lines":["Reuse date comparison.","Add the label.","Verify midnight and narrow screens."]}
{"action":"confirm","section":"plan","revision":3,"developer_reply":"message-03"}
{"action":"prepare","target":"owner/repo#new","existing":""}
```

Wait after each draft and use the returned revision. Never batch fictional confirmations on real work. The final draft response includes a private preview. For existing issues use owner/repo#number and the exact latest body. Preserve the base, reload before writing and verify the authorized diff. If the existing body has owner-written Intent, Spec or Plan sections, review them manually. Prepare returns an unpublished description. Publishing uses the authorized GitHub connector.

## Optional improvement review

Only after a direct user request, the agent can investigate a reported failure. Optionally use this read-only helper to tally verified observations.

```bash
python3 -B tools/issue_ops.py improve "$PROFILE" --request "Investigate repeated UI corrections"
```

If the developer requests a broader comparison, add --outcomes with an approved private copy of [the outcome template](../templates/outcomes.json), supplying verified repo, host and configuration from a matching Doctor context. Include one to three relevant issues with evidence and fully known results. Unknowns cannot count as successful checks. The helper never modifies policy, launches Doctor or reads other issues automatically.

## Recover from a GitHub issue

```bash
python3 -B tools/issue_ops.py resume "$PROFILE" --issue 7 --rev "$REV"
```

Inspect the issue body, all human decisions, linked PRs and authoritative SDLC records yourself. This command displays the latest structured checkpoint. It returns a nonzero status for missing or inconsistent history. A different revision or subsequent activity requires reconciliation. Manual checkpoints remain reviewable via GitHub even when no machine marker exists.

The helper verifies structured comments using a hidden marker, previous ID, revision, target and body digest. Preserve the marker. Reconcile manual comments and intervening activity directly. A digest cannot authenticate consent or prove a complete history. GitHub comments have no atomic lock across writers.

## Draft and review a comment

Use --summary and --next-action for Done and Next. Add --evidence only for a blocker, a useful link or the required delivery PR. The following example is illustrative. Replace the sample assertions with actual findings. Draft performs reads only.

```bash
python3 -B tools/issue_ops.py draft "$PROFILE" --issue 7 --rev "$REV" --phase blocked --summary "Scope reviewed" --evidence "Distance definition undecided" --next-action "Confirm road or straight-line distance"
```

For agent connectors that lack gh, read every page through the connector. A read-only offline simulation accepts --snapshot with a JSON object containing issue and comments from the GitHub REST format. Supply the entire issue response and a flat array of all comments. Snapshots cannot establish live readiness, produce a usable review ID or post.

## Explicitly approved post only

The default generic profile disables posts. The fictional demo is delivery-only and has an empty author allowlist. Before any real use verify the exact account, effective policy and grant. For an approved post, repeat the exact live draft command with **post** replacing **draft** and add both **--approved-id** with the printed review ID and **--approval-ref** with the actual decision reference. These values are supplied by the operator. The tool cannot authenticate the approver. Never use a generated ID as a substitute for consent.

Only the post subcommand can append a GitHub comment. It cannot create or edit issues, alter fields or merge PRs. A delivered update requires a matching same-repository PR and an approved Stop 3 comment. A pre-delivery update requires a verified milestone policy in addition to the explicit approval. Re-read the exact posted result and confirm its permalink. If interrupted, check GitHub before trying again. The CLI's duplicate guard covers identical structured content only. Reconcile semantically equivalent comments manually.

## Optional local integrity comparison

For approved SDLC engineering files only, operate.py fingerprint and compare accept a private folder, a temporary comparison file, --task, --rev and --records followed by exact files. They compare digests and never stand in for issue history. These commands are optional and have no role in saving task progress.
