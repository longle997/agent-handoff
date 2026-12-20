# Setup Doctor · current readiness

Run read-only during onboarding, after a material environment change or when the developer asks. Never start it merely because an ordinary task finished. Day-to-day work still checks the prerequisites and tests relevant to that task. Doctor never triggers an improvement review or scans completed tasks for performance trends.

## What to check

Inspect the host’s actual configuration, repository and selected issue, knowledge index, installed workflow, permissions and recovery capability. Resolve the project and relevant current branch before assessing gaps. No existing issue is required to brainstorm. For the CLI, choose an authorized existing open issue for a read-only probe. If none exists, use the manual checklist, mark issue checks unverified and never create a test issue to obtain a pass.

| Probe | Required evidence |
| --- | --- |
| policy | Effective owner permissions and operating limits. Show how a stale approval gets rejected. |
| workflow-execution | A safe dry run selects the right installed workflow and next approval step. Reading source alone is insufficient. |
| milestone-access | Verified issue-comment authority and applicable timing rule. Confirm the scope separately for issue creation and description edits. Do not test with live writes. |
| knowledge-review | Current project guidance and relevant code agree, or a scoped comparison explains the difference. |
| independent-review | A separate reviewer can inspect the expected evidence. Verify actual review completion during delivery. |
| recovery-drill | A fresh session can distinguish the confirmed issue brief, latest handoff, outstanding decision and first unfinished action. |
| rendered-ui | For visual work, verify that the host can render and inspect representative desktop and mobile states in an approved test environment. |
| design-reference | For visual work, resolve the reference and verify access and selection status. |
| runtime-diff-review | If installed files differ from the pin, verify approved adaptations. Unexplained differences block reliance on that runtime. |

## Verdict

- **HOLD** — project, issue, installed runtime or resume state cannot be trusted. Stop affected actions and state what independent work can proceed.
- **PARTIAL** — capability or fresh evidence is missing. Identify the affected action, including when authorized issue publication is unavailable.
- **CHECKS_MET** — all checks in the tested scope have support. This result grants no permission and makes no claim about untested integrations or previous product quality.

Use a 24-hour evidence window in the optional helper. Recheck changed capabilities even within the window. Inspect attestations independently. Return one verdict, the most important gap, evidence and next action using [the report](../templates/health-report.md). No automatic fix, change of policy or review of historical work.
