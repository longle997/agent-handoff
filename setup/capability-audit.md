# Capability audit

Use [the matrix](../templates/capability-matrix.md). Inspect permissions and evidence separately. A listed connector is a candidate. Mark a successful read only as read access. An explicit denial is blocked. An unavailable or untested capability is unverified.

| Capability | Smallest useful proof | Boundary |
| --- | --- | --- |
| Project and backlog | Read one scoped issue and head revision. Check existing assignments and PRs. | No status changes, test comments or dummy PRs. |
| Knowledge | Resolve the entry point, index and one domain document. Reconcile one statement against source. | A different revision warrants targeted inspection. |
| SDLC | Open the configured runtime, installation record, workflow references and approval rules. Explain one dry run. | Report source-only access separately. |
| Editor and terminal | Confirm the intended root, branch, working tree and safe check commands. | Run tests only in an authorized environment. A build can write output. |
| Data | Identify a disposable test fixture, safe access and cleanup method. | No production writes, copied secrets or live user data. |
| Design | Resolve the exact frame or accepted image and compare its state with the app. | Verify edit scope separately. Do not create a duplicate design group. |
| Browser | With permission, render a test state at the target dimensions and actually inspect the saved image. | Mark capture and inspection separately. |
| Reviewer | Identify a different authorized reviewer with access to the proof and diff. | Actual signed-off findings are required for review completion. |
| Recovery | Reopen a record after a session boundary and compare live state. | Local persistence and cross-host recovery are separate claims. |
| Contact | Confirm the approved recipient, channel and send boundary without sending. | A draft or visible account is no proof of successful delivery. |

Record who tested, where, when, scope and revision. Invalidate affected results after credential expiry, host changes, tool updates, a new workflow pin or scope change. When a host cannot run code, give an authorized executor the task ID, source revision, acceptance criteria and exact allowed actions. Verify returned evidence before reporting success.
