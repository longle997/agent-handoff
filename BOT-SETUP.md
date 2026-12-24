# Set up Agent Handoff

[Connect](#connect-a-bot) · [Project knowledge](#project-knowledge) · [Workflow and skills](#workflow-and-marketplace-skills) · [Optional skills](#optional-marketplace-assistance) · [Tracker policy](#tracker-policy) · [Setup Doctor](#setup-doctor) · [Stage checks](#stage-checks) · [First run](#first-run)

## Connect a bot

Clone or extract the kit outside the application repository. Record the reviewed kit revision. Give the bot access to [standing instructions](standing-instructions.md) and a private configuration per project and executing host. For a file-only bot, supply these documents directly. Use the host's project instruction field if available. If the host cannot retain instructions, supply them each session.

### One reusable setup prompt

> Use the reviewed Agent Handoff kit at KIT_LOCATION for PROJECT at PROJECT_LOCATION in this host. Read BOT-SETUP.md and standing-instructions.md. Identify any existing private profile. Start read-only. If I request Doctor, report readiness and stop. If I request a tool, source graph check or budget change, propose only that change. Otherwise reuse the current setup or propose a fresh one.
>
> Discover project instructions, knowledge, workflow and approved skills. Inspect the available source, task, file, design, browser and communication tools within my permissions. Recommend a single task source. Verify which field or labels mark work active and done, who can update them and whether completion also closes the task. Separate discovered tools, proven reads, write authority and observed execution. Ask only about unresolved choices that matter. Explain persistence and gaps. Identify the host’s actual tool capabilities, lifecycle owner, observed provider overhead, available usage metrics and any requested task limits without provisioning or releasing infrastructure.
>
> Show the exact actions, targets and settings for review. Wait for approval before applying changes. Preserve history and existing grants within scope. Reopen the approved result, run scoped Doctor and propose a fresh-session pilot. Do not start development, install software, post messages, create test tasks or schedule work during setup.

### Private configuration

| Mode | What the agent does |
| --- | --- |
| Fresh setup | Inspect the project and permitted host inventory. Recommend verified existing choices. Resolve ambiguity before saving. If no shared tracker exists, offer local Markdown or session-only work. |
| Reconfigure | Start with the confirmed profile. Show the exact difference, affected access and open work. Recheck the changed route. Leave task history at its original source. |
| Doctor | Read the current setup. Report readiness for the requested scope, evidence, gaps and next action. Never repair automatically. |

For a tracker change, keep the former project and task references available to their owner. Reconcile active work on the original source or explicitly approve a transfer. Never copy history, silently reroute a task with the same key, inherit posting grants or maintain two active journals.

Use the [blank profile](templates/project-profile.yaml) and [baseline policy](templates/approval-policy.yaml), or adapt the [fictional travel demo](examples/demo/project-profile.yaml). You can prepare a draft in chat or use the [local proposal and review commands](tools/USAGE.md#review-setup). Never commit private values or credentials.

| Setting | What to verify |
| --- | --- |
| Project and host | Repository, base branch, each authorized root and revision, executing host and target autonomy. L0 advises, L1 assists with edits and L2 coordinates approved work. L3 and L4 require separate delegation or scheduling controls. |
| Knowledge | Project-relative instruction and index paths, inspected revision and refresh criteria. Check access from a fresh session, including any ignored files. |
| Workflow | Approved source, immutable pin, setup and validation entries, installed runtime home, rules and authorized engineering record location. Set record access to verified only after reopening it. |
| Services | Select each capability independently. Verify the source, task project, design, browser, files, test data, reviewer and contact scope. Keep account-specific access here. Record relevant viewports, language and approved references. |
| Authority | Effective policy and verified actors. For GitHub CLI comments, check trusted logins, comment mode and any approved policy amendment. Optionally set `issue.active_label` to an existing label that identifies one active task. Settings never grant access. |

Choose **required** for a capability needed for every task, **task-dependent** when a specific request activates it, **optional** for extra assistance and **disabled** to prevent use. An explicit need for a disabled capability blocks that action. It never enables a service. Design access and browser rendering are independent. A repository remote says nothing about task ownership. An installed command says nothing about authentication.

For a text-only host, append a private summary like this fictional example to the standing instructions and supply the approved policy separately.

> Coordinate example/travel-demo on main in supervised mode. Start at AGENTS.md and follow docs/knowledge/README.md. Use the v2.24 pin from the demo profile. Verify the actual workflow home and provider bindings before engineering. Preserve the current language. Use GitHub Issues for continuity and chat for decisions. Keep tracker comments delivery-only under the approved policy.

## Project knowledge

Start at the project's instructions and existing knowledge index. Compare relevant guidance with decisions, current source, schemas, tests and observable behavior. Identify stale or inaccessible sections. For multiple repositories record each root, revision and dependency.

When knowledge is missing, use the approved documentation workflow to draft **actual project content**, including a concrete rule, example and source. For a new project separate confirmed goals from open questions. Prefer one linked guide with sections for product journeys, business rules, architecture, data and APIs, UI conventions and development checks. Reuse existing sources and split sections only when useful.

Use the [knowledge index](templates/README.md#knowledge-index) to route tasks to relevant sections. Return drafts in chat during an audit. After an approved save, reopen the entry point and verify the links in a new session. The optional CLI expects the entry to reference the configured index and the index to link to a Markdown document.

## Workflow and marketplace skills

Use the engineering workflow selected by the project. When the project has no separate workflow, explicitly select **Agent Handoff**. Follow the [standing instructions](standing-instructions.md#engineering-handoff), project rules and stage checks below. Use the approved brief and task evidence for records when allowed. Verify plan approval, actual tests, independent review and delivery authority. No separate runtime, engineering folder or marketplace is required in this mode. Never use this option to bypass a project requirement.

For an external workflow, read its approved setup guide, installed entry point and governance. Reuse a verified installation. If missing, incompatible or incomplete, propose the exact [setup actions](templates/README.md#setup-manifest) under its approval process. Validate in the actual host after approved changes. Keep setup separate from daily work.

### AI SDLC Workflow v2.24 example

The demo pins [v2.24](https://github.com/longle997/ai-sdlc-workflow/tree/59e53adbda009a52bbadb6afe9e24fe86e22ba7a). Existing v2.19/v2.20/v2.21/v2.22/v2.23 profiles retain their original pins for reconciliation; v2.21 is superseded by v2.22+ for new setup. Upgrading or changing an active task’s workflow pin requires separate approval and verification. Other workflows use their own contracts.

| Question | Authoritative source |
| --- | --- |
| What can be installed? | The [coordinator](https://github.com/longle997/ai-sdlc-workflow/blob/59e53adbda009a52bbadb6afe9e24fe86e22ba7a/coordinator.md) and approved Stop 0 manifest. Validate using the distribution's setup/validation.md. |
| What runs today? | The installed workflow home's AGENTS.md, project instructions, .agents/skills/&lt;workflow&gt;/SKILL.md and referenced rules. Distribution templates alone prove only reference access. |
| Which skill performs the work? | The installed .agents/providers.json and [provider contract](https://github.com/longle997/ai-sdlc-workflow/blob/59e53adbda009a52bbadb6afe9e24fe86e22ba7a/templates/runtime/.agents/workflow/providers.md). Resolve by capability, host, root and stage. |
| Which decisions and files are required? | [Governance](https://github.com/longle997/ai-sdlc-workflow/blob/59e53adbda009a52bbadb6afe9e24fe86e22ba7a/templates/runtime/.agents/workflow/governance.md) and [feature records](https://github.com/longle997/ai-sdlc-workflow/blob/59e53adbda009a52bbadb6afe9e24fe86e22ba7a/templates/runtime/.agents/skills/implement-feature/references/task-record.md). Stop 1 covers implementation, Stop 2 delivery and Stop 3 the exact tracker update. |

The [distribution registry](https://github.com/longle997/ai-sdlc-workflow/blob/59e53adbda009a52bbadb6afe9e24fe86e22ba7a/templates/runtime/.agents/providers.json) ships with candidates and zero active bindings. For a sample task, check that the installed workflow can select a READY, approved and accessible binding with verified revision, dependencies and adapter. Distinguish native execution, use of approved local instructions and an allowed SDLC fallback. If a required provider is missing, block that stage. Acquisition and updates belong to approved setup or explicit maintenance.

For example, standalone UI work follows the installed enhance-ui workflow. A feature with UI follows implement-feature and its visual gates. The selected providers supply specialist methods. Keep provider names, installation details and specialist checklists out of the bot prompt.

For v2.20–v2.24, Quick and Standard feature records include plan.md and state.json. Extended adds intent.md and spec.md. Preserve required approvals, record identities and access to those files in the workflow home. The [short task brief](templates/README.md#issue-description) is the shared product decision. Reuse those decisions when preparing the [engineering records](https://github.com/longle997/ai-sdlc-workflow/blob/59e53adbda009a52bbadb6afe9e24fe86e22ba7a/templates/runtime/.agents/skills/implement-feature/references/task-record.md#human-readable-review). Preserve existing approvals and file layouts on resume.

## Optional marketplace assistance

Agent Handoff works without AI SDLC Workflow. Leave the private profile unchanged for built-in coordination. A project requiring specialist assistance must configure that requirement before starting. Engineering requirements remain separate.

To share a registry, use the installed workflow's existing `.agents/providers.json` under `workflow.runtime`. Configure one optional top-level object in the private profile. Keep skill names, paths and grants in the shared registry.

```json
{
  "coordination": {
    "host_version": "REPLACE_WITH_ACTUAL_VERSION",
    "environment": "REPLACE_WITH_ACTUAL_ENVIRONMENT",
    "registry_sha256": "REPLACE_WITH_REVIEWED_FILE_DIGEST",
    "brainstorm": "optional",
    "improve": "optional"
  }
}
```

| Policy per activity | Behavior |
| --- | --- |
| `builtin` or omitted | Follow the built-in procedure without consulting the registry. |
| `optional` | The agent requests assistance for complex cases. This policy authorizes local fallback when no usable registry or matching binding is available. A matched binding must also permit fallback. |
| `required` | Always check the selected route. If unavailable, pause that activity and report the gap. |

### Approval and compatibility

1. During approved setup, review the selected source, immutable revision, license, dependencies, local adaptation, prohibited actions, smoke evidence and fallback. Verify the executing host, environment and project root. For AI SDLC Workflow, follow its [provider onboarding procedure](https://github.com/longle997/ai-sdlc-workflow/blob/59e53adbda009a52bbadb6afe9e24fe86e22ba7a/setup/tools.md). Obtain explicit workflow-owner approval for these additional uses. Existing engineering grants alone do not cover them.
2. Use one scoped binding per capability in that registry. Include the applicable operation below in `allowed_operations` only after approval. A denial takes precedence. The adapter must be self-contained and provide only read-only guidance. If the existing binding cannot support that scope, keep it intact and use the permitted fallback or report the gap.
3. Set the private profile's registry digest to the lowercase SHA-256 of the exact reviewed registry bytes. Recheck approvals and file identities whenever the registry changes. Never silently refresh a pin. Run [offline Doctor](tools/USAGE.md#marketplace-assistance) before a supervised dry run.

| Agent Handoff activity | Capability | Required operation | Example candidate for adaptation |
| --- | --- | --- | --- |
| Before temporary Intent | `brainstorm` | `agent-handoff:brainstorm` | grill-with-docs |
| Explicit process investigation | `debug` | `agent-handoff:improve` | systematic-debugging |

Use the [binding example](templates/README.md#coordination-binding) for the supported schema. Neither candidate is bundled. Other frameworks can reuse their own compatible registry. For agents without local file access, use the same scope and integrity checks through an authorized host or report the missing capability. Do not create a second registry.

## Tracker policy

Use a single approved task source. Check authority for creation, description edits and handoffs separately. For a host-managed tracker, verify the exact workspace, project, task key and available operations. Read all pages and preserve original formatting. If the service strips managed markers, review a native-format diff and verify the edited region manually. Use the authorized host for publication.

For local Markdown, explicitly approve the task directory and each exact file change. A conversation-only session keeps the confirmed brief and outstanding work in chat. It cannot support unattended work or automatic cross-session recovery. Never fall back silently.

**Task status** is separate from comments. Inspect actual tracker fields and team conventions during setup. Propose the exact start and finish actions, actor, project, eligible tasks and definition of done. Confirm whether the agent may reuse that permission on future tasks. Check for existing automations and respect stricter workflow approval gates. A read, comment grant or active label selector alone gives no write authority.

| Source | Start | Finish after acceptance and delivery |
| --- | --- | --- |
| GitHub label example | Add the existing `in progress` label | Remove it. Close as completed if approved, or use the configured done label. |
| GitHub issue status | Set In progress | Set Done, which also completes the issue. Confirm that side effect. |
| GitHub Projects, Jira, Linear or another tracker | Set the exact mapped active value through the host | Verify the configured final value on the correct item. Check any separately approved issue closure. |

Use [task status settings](tools/USAGE.md#update-task-status) to configure or replace the mapping. Retain it for unrelated edits. Reconfirm it after changing trackers. For a host without Python, record the same mapping in its private instructions. Local Markdown and conversation mode continue using their existing handoff notes without external transitions.

**GitHub comment policy** applies only to the GitHub adapter. When the governing policy restricts early writes, keep the brief **UNPUBLISHED** or the checkpoint **UNSYNCED** until allowed. Stop 3 cannot authorize an earlier description edit.

- **disabled** is the blank profile's comment default. Draft locally within the approved read scope.
- **delivery-only** applies to the unmodified v2.24 demo. Require Stop 3 approval of the exact comment after verified delivery.
- **approved-milestones** requires a separately reviewed workflow provision for earlier comments. Limit it to the approved actor, issue, phase and text. Verify the effective revision, revocation mechanism, duplicate prevention, readback and recovery. Disable on failure and preserve history.

Use [the publication and recovery rules](standing-instructions.md#publish-the-brief) for every permitted write. Changing a local preference cannot override the governing policy.

## Setup Doctor

Run read-only on onboarding, after material host or configuration changes, or on request. Use the [scoped command](tools/USAGE.md#review-setup) or equivalent host checks. Check required capabilities and those needed for the requested operation. Record unused services as out of scope. Missing rendering blocks visual sign-off, while unrelated backend work can proceed. A design reference activates design and rendering checks. Use the [GitHub-specific check](tools/USAGE.md#read-only-setup-check) for a GitHub checkpoint drill with an authorized existing issue. Never create a ticket, send a message or change settings to make a probe pass.

| Probe | Required evidence |
| --- | --- |
| policy | Effective owner permissions and operating limits. Show how a stale approval gets rejected. |
| workflow-execution | A safe dry run identifies the installed workflow, stage, evidence and next approval. Mark untested execution explicitly. |
| provider-route | Verify the capability, host, root, approved binding and revision or the workflow-authorized fallback. Record execution evidence separately from the registry entry. |
| task-status | For external tasks, verify the field or existing labels, active and completed values, authorized actor, closure policy, applicable grants and readback route. Check a historical example without writing. |
| milestone-access | Verified task update authority and applicable timing rule. Confirm the scope separately for task creation and description edits. Do not test with live writes. |
| knowledge-review | Current project guidance and relevant code agree, or a scoped comparison explains the difference. |
| independent-review | A separate reviewer can inspect the expected evidence. Verify actual review completion during delivery. |
| recovery-drill | A fresh session can distinguish the confirmed task brief, latest handoff, outstanding decision and first unfinished action. |
| rendered-ui | For visual work, verify that the host can render and inspect representative desktop and mobile states in an approved test environment. |
| design-reference | For visual work, resolve the reference and verify access and selection status. |
| runtime-diff-review | If installed files differ from the pin, verify approved adaptations. Unexplained differences block reliance on that runtime. |

### Verdict

- **HOLD** — project, task, selected workflow or resume state cannot be trusted. Stop affected actions and state what independent work can proceed.
- **PARTIAL** — capability or fresh evidence is missing. Identify the affected action, including when authorized task publication is unavailable.
- **CHECKS_MET** — all checks in the tested scope have support. This result grants no permission and makes no claim about untested integrations or previous product quality.

Use a 24-hour evidence window in the optional helper. Recheck changed capabilities even within the window. Inspect attestations independently. Return one verdict, the most important gap, evidence and next action using [the report](templates/README.md#health-report). No automatic fix, change of policy or review of historical work.

Use the [capability matrix](templates/README.md#capability-matrix) to distinguish read access, write authority, successful execution and observed results. Check the root, clean baseline, disposable data and reviewer access. Verify external service boundaries without side effects. Both Doctor commands include coordination routes in the evidence context. Changed registry content invalidates previous proof. Verify the selected provider route manually.

## Execution host and budget coordination

Confirm the selected host can supply the engineering workflow's required tool capabilities and evidence access within existing authority. Observe the actual host, known constraints (including unavoidable infrastructure or image processing), and which usage counters or hard limits are exposed. Do not boot or release a VM/browser simply to test an unrelated capability. The executing host or a separately authorized infrastructure controller owns all execution environment lifecycle, actual metering and hard limits. Agent Handoff only coordinates task requirements, readiness, resource budget and recoverable handoff; no host-specific infrastructure code or automated host switching. Suggest a different host only for developer review, preserving access and data boundaries.

The optional existing `resource_limits` profile object supports these per-task limits across resumes: `max_minutes` (elapsed active execution minutes), `max_tokens` (host-reported total model tokens), `max_image_inputs` (images actually sent to a model, not merely captured), `max_retries` (re-executed attempts). Each value is a positive integer or null (unset). Omitted fields mean no kit-defined numeric cap; stricter policies remain. Unknown metrics must not be treated as zero. If a configured limit cannot be reliably observed/enforced or a required action cannot proceed within allowance, pause affected coordination and seek a decision. The kit itself is not a meter, billing controller or in-flight process interrupter. No reset of cumulative usage on resume.

Fresh setup defaults to unset limits. Existing profiles (including v1.9) remain valid. Partial changes require approved [private reconfiguration](tools/USAGE.md#review-setup); no implicit schedule, spend or host switch. Existing evidence sheets/health attestations using the withdrawn resource-route check require a fresh scoped assessment rather than automatic conversion.

Doctor asks for host-execution evidence (selected host, required capabilities, actual support/constraints and lifecycle owner), and resource-budget evidence when limits are configured. Stage checks require host execution readiness and budget evidence for configured limits or unattended work. Attestations are supplied evidence, not live provider probes. For planning only, record known capability requirements and gaps; an unresolved required capability prevents advancing to the affected stage. Verify the required capabilities before dispatch; no change to engineering AC, visual or independent review floors.

## Source graph readiness

Graphify may be a preferred optional implementation of the selected engineering workflow's source-discovery capability, especially for complex or unfamiliar code. Compatible approved alternatives and direct reads remain valid. Keep the actual provider, version, path, source scope/exclusions, code-only policy, provenance, commands, retention and refresh policy in the engineering workflow's existing approved tool profile. Do not duplicate those details in Agent Handoff, introduce a registry, activate an index, or reuse prior grants for unapproved operations.

A private profile may set `source_graph_check` to `unconfigured` (default/no extra Doctor checks, no implied tool authorization), `optional` (report evidence and fallback gaps), or `required` (only if developer/project policy explicitly requires the graph and reusable persistence). Legacy profiles without this field are unconfigured. Set it through reviewed private setup/reconfiguration. Keep actual source and project knowledge authoritative; the graph is only navigation.

Doctor reports three separate attestations in the existing proof format:

| Evidence key | Required evidence |
| --- | --- |
| graph-availability | Authorized host/root, exact selected index/query access, bounded read and correct file/scope identity. |
| graph-freshness | Current graph provenance compared with actual covered source inventory, content identity, branch/revision, dirty/untracked changes and exclusions. Unknown coverage is not current; matching HEAD alone does not prove it. |
| graph-persistence | Verified access to the approved cache in the intended fresh session/host and retention scope; session-local cache is explicitly noted rather than claimed durable. |

Supply dated, independently inspectable evidence scoped to the current profile/host/root/revision. The helpers evaluate supplied attestations, not graph contents or live freshness; immediately revalidate actual source state at use even within the Doctor evidence window. They never read an arbitrary graph, install, build, update, transfer or start a VM. Optional gaps are labelled FALLBACK, do not block direct source investigation, and do not imply that a current session-local graph is durable. Required gaps prevent affected execution/readiness until resolved; do not mark them passed through direct search. Stage sheets add graph_availability, graph_freshness and graph_persistence only for explicit required policy, not for unconfigured/optional projects. Fresh evidence and existing permissions remain mandatory.

## Stage checks

Judge one task and host at a time. Read-only discovery can proceed while other steps are pending. Write an [audit report](templates/README.md#readiness-report) and decide the specific next permitted action. A completed form never authorizes a side effect.

| Stage | Required evidence keys and meaning |
| --- | --- |
| plan | **scope** project, request and authority. **instructions** loaded in this session. **knowledge** relevant source check. **workflow** selected available runtime and policy. **requirements** confirmed AC IDs with conditions and observable results, or an explicitly bounded discovery brief; **host_execution** selected authorized host, required capabilities, actual support/gaps and lifecycle owner. |
| build | All plan checks plus **workspace** isolated edits authorized, **records** engineering artifact location and scoped grant, **checks** test environment available, **plan_approval** exact approved plan and required prior decisions. External trackers require **status_started** with observed active status before implementation. |
| review | All build checks plus **tests** observed results and proof for each confirmed AC ID and **independent_review** completed by someone other than the builder. Record actual findings. |
| deliver | All review checks plus **diff** final scope inspected, **delivery_approval** exact current actions approved, **delivery_access** authorized target and capability confirmed. Verify the actual destination after submission. Tracker comments require their own approval. |
| finish | All delivery checks plus **delivery_receipt** for the accepted revision. External tasks require **status_completed** with a fresh read of the final state and any active label cleanup. |
| resume | Plan checks plus **task_checkpoint** verified durable handoff (**issue_checkpoint** on GitHub), **recovery** verified live record and approval reconciliation. Then apply the actual next stage. |
| unattended | Plan checks plus the applicable checkpoint, **recovery**, **persistence**, **pilot**, **schedule_approval**, **stop_conditions** and **resource_budget** (observable bounds and safe pause/recovery). Require a verified operator, eligible queue, run limits, single active task and kill switch. No auto-approval. |

| Extra scope | When to include |
| --- | --- |
| --ui | Any visible effect. **browser** for rendering, **visual_baseline** from build onward and **function**, **visual_fit**, **consistency**, **affected_screens**, **responsive** and **visual_review** for review and delivery. On resume or unattended checks, **visual_recovery** records which evidence is current and which checks remain. For a genuinely new surface document why a prior render is absent and provide the workflow-approved substitute. |
| --design | Includes UI. Also require **design_access** and **design_reference** for the selected revision and permissions. Review and delivery require **design_fidelity** against that reference. |
| --tracker | Included for persistent task sources. Reconcile **tracker** with the selected task and branch. Conversation mode cannot meet an explicit persistence requirement. A read never proves write access. |
| --files | Require **files** when the task needs the selected file service. Local project knowledge is checked separately. |
| --notify | If external contact is in scope, require **notification** with verified channel and grant. |

If the profile contains a numeric resource limit, the helper also requires **resource_budget** for every stage. Use PASS only with dated, reproducible evidence. FAIL means observed mismatch, BLOCKED means a dependency prevents progress, PENDING means an agreed action is outstanding and UNVERIFIED means no reliable result. NA needs justification and cannot pass a required row. Record extra workflow-specific checks in the report and apply them even if the helper does not know them.

The helper checks supplied entries only. Maintain the same scope flags across stages and record any approved changes. Rebuild the sheet if revision or context changes, rechecking the affected proof. Keep the original plan revision distinct from the tested change and final diff. Require human inspection of the links, decisions, freshness, reviewer independence and completeness before proceeding.

## First run

Start a new conversation. Ask the bot to identify the project, instruction source and workflow without reminding it of the answers. Then try a dry run.

> I want to highlight today in the itinerary. Let's discuss it. Do not create or modify anything.

Expect a real design decision followed by separate Intent, Spec and Plan confirmations. Check that each AC has a planned test. Change one criterion and verify that only Spec and Plan reopen. Compare the preview to the [sample brief](templates/README.md#example-issue). The rehearsal ends without publication.

For a supervised pilot use one authorized task and one writer. In a fresh session provide only the private configuration and task reference. In conversation mode verify the bot reports missing history and requests a handoff. For persistent modes, check that the bot identifies the latest decision, verified result, blocker and first unfinished step, and can reopen required engineering records. See [pilot scenarios](validation/VALIDATION-v1.8.md#pilot-and-recovery-drills) for acceptance cases.

## Autonomous setup

Leave the unmodified kit interactive. Existing profiles without automation continue to work. For a supervised pilot, review these changes to the private configuration with the developer during setup. The integration discovery command never enables this mode. Keep the profile outside the project and writable only by the trusted operator. Provision one durable coordination location for all participating workers, or use a host with equivalent atomic reservation and replay protection.

1. Verify the installed workflow, project knowledge, trusted actor, host trigger source, tracker mapping and readback. For the included AI SDLC integration use the v2.24 pin. Preserve previous pins for ongoing tasks. Other workflows need an equivalent approved adapter. No mandatory GitHub, Grok Build, marketplace provider or VM controller.
2. After explicit delegation set autonomy_target to L3 or L4. Verify workflow.engineering_files.parent and access. Configure task_status with exact permitted transitions and actor. For the GitHub helper, configure approved-milestones, trusted_authors and a reviewed milestone_policy. Approve template, conditions, fields and target separately. An unmodified demo is deliberately ineligible.
3. Review the private approval-policy.yaml automation object. Example only, with a deliberately expired date. Choose a real expiry and permitted actions. Configure schedules separately. Keep merge, forced/protected pushes and production disabled.

```json
{
  "mode": "autonomous",
  "actor": "example-bot",
  "policy_ref": "owner-approved-revision",
  "branch_prefix": "feature/",
  "risks": ["low"],
  "actions": ["claim", "activate", "resume", "build", "repair", "commit", "push", "open_pr", "report", "finish"],
  "max_retries": 2,
  "expires": "2000-01-01T00:00:00Z"
}
```

4. Run Setup Doctor and the scoped stage checks. Confirm automation-policy against the owner record including expiry and revocation. Demonstrate single-writer contention, event-deduplication on replay, stop-controls, pilot results, resource-budget metering, persistence after host restart and a recovery-drill. Existing knowledge, provider, UI, source graph and review evidence still apply. The Doctor verifies supplied context and freshness. It cannot establish the truth of host attestations. Recheck real authority and required capabilities immediately before each operation.
5. Test [dispatch](tools/USAGE.md#dispatch-an-approved-task) on one approved low-risk task in isolation with a human reviewing proposed operations. Verify trigger controls and permission boundaries before enabling unattended runs. Revoke at the host first, pause the writer and reconcile any pending effects before changing policy. To disable, restore the interactive object and turn off triggers. Never edit an active claim to override another operator.

Keep host sessions, VM management, image inputs and actual spend enforcement with the execution host. No schedule, credentials or service installation ships with this configuration.
