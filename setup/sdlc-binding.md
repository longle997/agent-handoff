# Bind an engineering workflow

## Set up and validate the SDLC workflow

1. **Discover.** Inspect project instructions, workflow directories, version records and available agent capabilities. Identify the approved source, exact version or commit, setup entry point, daily workflow entry points and required tools. Distinguish a configured workflow from an example, a shared template or a local-only installation.
2. **Choose the setup path.** Reuse a working installation. If a workflow is required but missing, incomplete or incompatible, use its approved setup guide to prepare a proposal. If no workflow is specified, establish whether one is required before choosing a default. Never silently substitute a different process for a required workflow.
3. **Propose exact actions.** Identify affected roots, files, commands, dependencies, versions, permissions, authentication, costs, data sharing and validation checks. Preserve existing work. Obtain the applicable setup approval before installing, modifying configuration or publishing shared knowledge. Run only approved actions. Use secure sign-in flows and keep credentials out of chat.
4. **Validate in the actual agent environment.** Confirm the intended version is available, open the selected workflow and its required references, and verify project knowledge routing. Run authorized smoke checks for the relevant tools. Dry-run a sample request without editing application code. Identify the workflow, knowledge sources, approval points and expected evidence. Report untested capabilities separately.
5. **Use the workflow for daily work.** Name the selected procedure and mode, follow its planning, review and delivery requirements, and record evidence. Avoid rerunning setup for each task. If the agent can only read instructions, distinguish manual guidance from native execution. Where a mandatory capability is missing, pause only the affected action and explain the gap.

## Optional profile for the AI SDLC Workflow kit

Use this profile only when the project selects [AI SDLC Workflow v2.19](https://github.com/longle997/ai-sdlc-workflow/tree/a6b9a08759f0c078ab80db1104859438e8c3d24b). Its reference commit is `a6b9a08759f0c078ab80db1104859438e8c3d24b`. Other projects can supply their own approved source and version.

- **Initial setup.** Follow the complete kit’s `README.md` and `coordinator.md`. Review the exact Stop 0 action manifest before changes. Validate with `setup/validation.md`. Confirm the configured knowledge index in the workflow home’s `AGENTS.md` and link relevant project documents. Distinguish the kit’s technical guidance from the project’s own product and business knowledge.
- **Daily work.** Use the configured runtime’s `.agents/skills/<workflow>/SKILL.md` and referenced rules. The distribution’s `templates/runtime/` is a setup source. Its presence alone does not prove installation.
- **Routing.** Use `implement-feature` for new behavior, `fix-bug` for defects, `enhance-ui` for standalone UI work, `refactor-code` for restructuring, `explain-code` for explanations and `documentation` for knowledge creation or refresh. Apply the feature workflow’s own visual steps for UI inside a feature.
- **Approvals.** Quick and standard features require plan confirmation. Extended features require separate intent, specification and plan confirmations. Respect task-record permissions, Stop 1 for implementation, Stop 2 for delivery and Stop 3 for the exact tracker comment. Keep any required independent review and visual acceptance separate.


## Bot intake versus engineering modes

For new ideas, always use the three short developer confirmations before issue publication. This is the product conversation. The selected engineering mode still determines its own artifacts and gates. Quick and standard implementation may reuse the confirmed brief as input. Do not repeat already settled questions. Respect distinct approvals where the runtime requires them.

## GitHub task tracking

Read [the issue policy](milestone-policy.md). GitHub is the coordination record. Required engineering artifacts remain governed by the installed workflow. Do not silently bypass v2.19 tracker timing or replace its mandatory files.

## Runtime check

For the v2.19 profile, resolve the real workflow home and applicable project roots. Verify the installed references against the approved distribution and any configured adapters. Read the installed workflow home and target instructions, relevant skill, execution contract and governance at their actual paths. Confirm the knowledge index resolves and a selected provider can perform its job. Keep credentials and provider configuration out of the kit.

| Host result | What to do |
| --- | --- |
| Verified runtime | Invoke the named skill explicitly with the selected mode, task and scope. |
| Reference files only | Report reference access. If approved, coordinate a handoff to a host with a verified runtime. Never claim native execution. |
| Missing, stale or incompatible runtime | Mark the affected capability pending or blocked. Present [a setup manifest](../templates/setup-manifest.md). Apply only approved actions, then smoke-test in that host. |
| Different workflow | Map its own setup guide, immutable revision, records, gates, review rules and commands into the profile and policy. Do not invent equivalent commands. |

Daily feature calls use the installed procedure. A standalone audit never invokes the installer. An optional manual alternative needs explicit authorization if it replaces a required process. If the workflow is optional and no engineering work is requested, perform only the requested analysis.

For v2.19 review the pinned [coordinator](https://github.com/longle997/ai-sdlc-workflow/blob/a6b9a08759f0c078ab80db1104859438e8c3d24b/coordinator.md), [governance](https://github.com/longle997/ai-sdlc-workflow/blob/a6b9a08759f0c078ab80db1104859438e8c3d24b/templates/runtime/.agents/workflow/governance.md) and [feature records](https://github.com/longle997/ai-sdlc-workflow/blob/a6b9a08759f0c078ab80db1104859438e8c3d24b/templates/runtime/.agents/skills/implement-feature/references/task-record.md) when relevant. The SDLC kit remains a separate dependency.
