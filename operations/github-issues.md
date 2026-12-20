# GitHub Issues as task memory

## Publish the short brief

Use the approved GitHub connector in the agent host. The issue description contains [Intent, Spec and Plan](../templates/issue-description.md). See the [worked example](../examples/demo/confirmed-issue.md). Temporary content, rejected alternatives, approval transcripts and routine logs stay out of GitHub.

1. Complete [the three confirmations](idea-to-issue.md). Verify the developer approved the exact content and publication target. Prefer one combined plan-and-publication decision. If publication is already covered by valid authority, never ask again. Confirmed planning does not authorize unrelated writes.
2. Check the effective tracker policy, source identity, visibility, write scope and posted content. Use the connector’s create-issue action for an approved new task after searching for duplicates. Supply the reviewed title and description only. Do not add labels, milestones or assignees.
3. For an existing issue, fetch the latest body and comments. Preserve developer-authored text, attachments and references. Replace only the explicitly approved brief region. If all three sections already exist, compare their content before proposing a minimal edit. Never duplicate them. On a conflict show the relevant diff and wait. If unchanged, skip writing.
4. Immediately before publishing, compare the current target and source with the reviewed preview. Stop on unexpected edits or an ambiguous target. Re-read after publication and verify the exact three sections and preserved surrounding text. Return the issue URL only after verification. Reconcile an uncertain result before any retry.
5. If the connector, permission or applicable workflow blocks publication, show the ready-to-paste body once as **UNPUBLISHED**. Do not claim it is synced. Existing SDLC approval rules remain in force. A profile setting cannot grant authority.

## Minimal task tracking

- Add a short resume note only for a pause, transfer, material blocker or delivery when the next action changed. A normal task that runs through without interruption needs no intermediate comments. Resume from the issue body and latest reliable note. Keep detailed evidence in the authorized PR or test output.
- Read the issue and every comments page before drafting. Keep one active writer. Use [the checkpoint format](../templates/handoff.md) as a concise append-only comment. Keep test results scoped. If a value is unknown, explain the gap.
- Confirm issue visibility, authorized posting account, workflow, publication phase, approved text and revision. Use public-safe evidence links. Omit secrets, contacts, local paths, private prompts, raw screenshots with user data and private approval messages. Do not notify other users by mentioning them.
- Re-read immediately before posting. Abort on changed issue, conflicting checkpoint or new decision. Post once and read it back. Compare the exact text, account and target, then keep the resulting permalink as evidence. After timeout, inspect the live thread first.
- An approval reference is a pointer to verify. A comment, review ID or template never grants authority by itself.

## Policy boundary

The unmodified AI SDLC Workflow v2.19 permits an exact approved tracker comment after delivery at Stop 3. For this configuration use **delivery-only**. For earlier milestones return an UNSYNCED draft in chat. To permit live progress updates during work, apply a separately reviewed change to the governing workflow first. See [the proposed change](../setup/milestone-policy.md). A profile edit alone cannot override that policy.

Modes are disabled, delivery-only and approved-milestones. Disabled always permits local preparation within read scope. Approved-milestones still requires the applicable authorization for each comment. Identity must be allowlisted in the private profile. Human comments always require contextual review.

## With a connector or without Python

Use the available GitHub connector to read the full issue thread. Follow the checks above. When a comment is authorized, use Done and Next. Add one blocker or a proof link only if it matters. GitHub already records time and author. This is a manual checkpoint. Verify its actual GitHub author. For resumption, inspect the source comments directly. If the connector cannot read the entire thread, report incomplete history. Never create a local task journal as a fallback.

## With the optional CLI

The CLI adds a hidden marker, previous comment ID, full revision, target and body digest. Keep this marker intact, including when using a connector to publish an authorized CLI draft. Only comments produced in this format can pass its automated chain check. Manually formatted updates need visual reconciliation. Do not mix formats without reconciling all intervening activity.

For the CLI, only the explicit **post** command writes remotely, and it writes a comment. The agent connector handles issue descriptions separately. It uses the authenticated GitHub CLI. The command rechecks actor, target, body, configuration, history and current approval identifier. A delivered checkpoint must include a verified same-repository PR link matching its head SHA. A review ID binds a draft to the observed issue. The operator must verify the actual grant. There is no atomic lock across GitHub comments. If a race occurs, stop and reconcile competing updates. Hashes help detect drift and do not authenticate an approval or prove that an entire history was never deleted.
