# AI Agent Operating Kit · v1.2

A fresh setup for coordinating AI-assisted development through GitHub Issues. Start with one project and one execution environment. The kit works as written instructions with optional offline checks and a separate GitHub helper. No daemon, plug-in, external service or account is installed.

**Using a bot?** Start with [the bot setup guide](BOT-SETUP.md). For the complete workflow, see [standing instructions](standing-instructions.md). Use the [fictional example](examples/demo/agent-handoff.md) as a model for your own private handoff.

## Bot workflow in v1.2

Read [the big picture](operations/overview.md) and [the idea conversation](operations/idea-to-issue.md). For a new idea, brainstorm with the developer. Confirm temporary Intent, Spec and Plan one at a time. At the last confirmation show the full proposed issue and destination. Once authorized, publish the approved text together in the GitHub issue description. Keep comments to Done, Next and an optional blocker or proof link when a real handoff occurs. No separate bot task folder.

Use [Setup Doctor](setup/health-check.md) for current readiness. Run [continuous improvement](operations/continuous-improvement.md) only on explicit developer request. No automatic retrospectives.

The engineering runtime remains a separate dependency. Review [the policy boundary](setup/milestone-policy.md) before enabling live issue writes.

## 1. Start here

Clone this repository or extract its source archive outside the product repository. Give the agent access to this folder and your permitted project sources. If your agent cannot open archives, use a customized copy of the demo handoff or provide the files directly. Separate hosts may require their own copies. Access to a private file in one chat may not transfer.

Copy this first-run prompt into the target agent.

> Use the AI Agent Operating Kit for a read-only onboarding audit. Read standing-instructions.md and setup/onboarding.md. Use the selected project’s private profile if present. Otherwise start with templates/project-profile.yaml and templates/approval-policy.yaml as a baseline. Find the actual project knowledge and SDLC runtime. Distinguish what you read, what you executed and what persists. Use GitHub Issues for task history. Run the read-only setup health procedure. Report a verdict, evidence, gaps and the next permitted action. Propose exact setup actions for missing capabilities. Do not modify files, profiles, designs, tickets or schedules, start development, install anything or send messages. Leave ongoing work undisturbed.

After the audit, authorize only the exact configuration or record writes you want. Verify the setup in a new conversation before relying on automatic recovery.

## 2. How responsibilities fit together

| Layer | Authority | Example decision |
| --- | --- | --- |
| Owner | Intent, priority, authorization | Which distance definition is acceptable? |
| Operating kit | Coordination, evidence and escalation | Which host can run and inspect the application? |
| Private profile | Project-specific locations, host and tools | Which repository, index and workflow pin apply? |
| Project knowledge | Product concepts and domain rules | What defines one itinerary day? |
| SDLC runtime | Engineering lifecycle and approvals | Which records and checks are required? |
| Live evidence | Observed state of the implementation | Did the control fit at the approved width? |

The profile selects a process. The host must still have access to that process and the necessary tools. Keep existing owner permissions, host constraints and workflow approvals in force.

## 3. Fresh setup options

**Agent-only setup** follows [onboarding](setup/onboarding.md), [project discovery](setup/project-discovery.md), [SDLC binding](setup/sdlc-binding.md), [the capability audit](setup/capability-audit.md) and [stage checks](setup/readiness-validation.md). The agent can prepare a profile and results in chat when file writes are unavailable. Reattach materials when necessary. For operating instructions, use [standing instructions](standing-instructions.md).

**Local setup** uses Python 3.9 or later and the standard library. From the extracted top-level folder, run one of the following after authorizing the new private directory. Replace the path with a new, owner-only location whose parent exists.

```bash
python3 tools/operate.py init ../private-demo --template demo
```

For a blank project use `python3 tools/operate.py init ../private-new-project`. The helper refuses to overwrite an existing folder. It writes a proposed profile and baseline policy only. The .yaml files use the JSON subset of YAML so Python can read them without a package install. Keep quoted keys, double-quoted strings and JSON booleans when editing. Avoid YAML comments, shortcuts and unquoted fields. No credentials belong here.

## 4. Fill the private profile

- Set project name, repository, base branch, actual executing host and intended autonomy. Use L0 for advice, L1 for assisted edits, L2 for coordinated approved tasks. L3 and L4 indicate future delegated or scheduled work. Labels never grant permission.
- Enter the project instruction and knowledge index paths relative to the project root. Record the inspected revision. Follow the project’s own conventions.
- Set the workflow source, immutable pin, version, setup, validation and governance entry points. Enter the installed workflow home under `workflow.runtime` only after inspection. A reference-only assistant can prepare the handoff for a verified executor.
- For engineering artifacts only, set `workflow.engineering_files.parent` to the approved SDLC path and its `access` to `verified` after confirming re-access. Task progress and recovery live on the GitHub issue. Set `issue.trusted_authors` to verified GitHub logins for agent checkpoints, never inferred identities. Validate task-specific file grants separately. Review the service, viewports, channel and policy settings. Keep separate private folders for different hosts.
- The example is intentionally incomplete. Verify workflow location, engineering artifact access and the comment policy separately. Never type invented values to satisfy the checker.

## 5. Inspect a local layout

Replace the two example paths with authorized local roots. The workflow home contains its own AGENTS.md and installed .agents folder. To inspect only the project, omit the runtime option.

```bash
python3 tools/operate.py inspect ../private-demo --project-root /path/to/project --runtime-root /path/to/workflow-home --skill implement-feature --ui
```

This read-only check looks for nonempty readable files within the supplied roots. Its optional runtime layout check supports the selected v2.19 distribution. Check other workflow layouts manually. Presence cannot prove correct installation, revision or native skill execution.

## 6. Audit one stage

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

## 7. Use the issue for task progress and check setup quality

Read [the GitHub procedure](operations/github-issues.md) and [example issue](examples/demo/confirmed-issue.md). During a task, verify progress in context without narrating every step. On return read the confirmed issue, newest relevant handoff, current branch and approvals. Use the [recovery drill](operations/recovery.md) to test continuity without relying on the previous conversation.

Run [Setup Doctor](setup/health-check.md) on onboarding, after material changes to the environment or on request. The [command guide](tools/USAGE.md) covers the optional brief helper, read-only doctor, resume and issue comments.

| Verdict | Meaning |
| --- | --- |
| HOLD | Critical issue detected. Investigate before relying on affected automation. |
| PARTIAL | A capability or current proof is missing. |
| CHECKS_MET | Checks for this scope have supporting evidence. Inspect attestations and apply approvals separately. |

GitHub CLI is optional for the rest of the kit. With a connector-only agent, apply the same checks manually. In all modes, a diagnosis alone cannot change permissions.

## 8. Run the pilot

Start with [pilot scenarios](validation/pilot-scenarios.md). Use one task, one writer and the smallest realistic scope. Demonstrate that a second session can recover the task. Record tests and reviewer feedback. A dry run is a rehearsal. A live pilot requires an approved plan and actual implementation evidence.

## 9. Daily operation

Use [task management](operations/task-management.md), [progress monitoring](operations/monitoring.md) and [notifications](operations/notification.md). Never start continuous improvement from daily tasks. The GitHub issue owns task coordination. The engineering workflow owns its required artifacts. Issue updates and external communications require applicable authorization. For the CLI, only the explicit post subcommand can append a GitHub comment. The authorized agent connector publishes the issue description. No command sends mail, schedules tasks, deploys or merges.

## 10. How the twelve gaps are covered

| Gap | Procedure | What remains to prove |
| --- | --- | --- |
| G01 Persistence | New-session test | Correct retrieval without prompting |
| G02 SDLC runtime | Binding and layout inspection | Actual invocation in the intended host |
| G03 Project configuration | Profile and baseline policy | Owner-approved, verified project values |
| G04 Continuity | Issue checkpoint and live comparison | Cross-session access to canonical records |
| G05 Review | Separate reviewer and proof | Independent inspection of actual changes |
| G06 Tools | Scoped capability audit | Each required read, execution or permitted write |
| G07 Knowledge | Targeted freshness review | Reconciliation with the current revision |
| G08 Requirements | Decision and acceptance examples | Resolution of material ambiguity |
| G09 Authority | Policy and stage checks | Exact valid approvals |
| G10 Monitoring | Status and stop rules | Recovery from a real interruption |
| G11 Scheduling | Disabled by default | Approved scheduler and working stop controls |
| G12 Improvement | User-requested review of a specific problem | Evidence that a corrective change worked |

## 11. Validation and readiness

Run `python3 -B -m unittest discover -s validation -v` after extracting. See [the release validation report](validation/VALIDATION-v1.2.md) for package checks. The [operational readiness procedure](setup/readiness-validation.md) assesses a real project separately.

The examples, tests and templates include no live grants. Editing a form cannot change tool permissions. Keep private copies of project profiles, handoffs, approval records and evidence outside this repository.
