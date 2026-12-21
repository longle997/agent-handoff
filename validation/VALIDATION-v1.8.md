# Release validation · Agent Handoff v1.8

21 December 2026 · Python 3.12 · Local offline test suite

Run `python3 -B -m unittest discover -s validation -v` from the extracted directory. The suite runs the command-line helper in temporary directories with synthetic evidence. No additional packages are needed.

| Group | Result | Checks |
| --- | --- | --- |
| 01–04 | Passed | Internal paths and section links, generic initialization, overwrite refusal and incomplete example |
| 05–09 | Passed | Complete synthetic sheet, blank evidence, visual failure, missing independent review and removed check |
| 10–14 | Passed | Changed revision, project, policy and flags, disabled unattended mode |
| 15–19 | Passed | Matching snapshot, changed or missing record, different task and duplicate keys |
| 20–24 | Passed | Layout presence, escaped path, unexpected pin, forbidden merge and chat-only contact |
| 25–28 | Passed | UI detection from changed paths, scope drift, pending visual recovery, design mismatch and nonvisual edits |
| 29 | Passed | Layout checks with both workflow pins and a missing Spec template |
| Issue 01–06 | Passed | Simulated posting, duplicate refusal, policy, stale draft, edits, untrusted author and competing updates |
| Issue 07–12 | Passed | Wrong target, unsafe mention, missing PR, later decisions, read-only diagnostic and outcome integrity |
| Issue 13–17 | Passed | Pagination, incomplete history, timeout recovery, stale evidence and registry changes and Doctor independence from task outcomes |
| Issue 18–20 | Passed | Real temporary Git checkout with dirty-tree and broken-link detection, simulated PR receipt and disabled posting |
| Issue 21–26 | Passed | Read-only status, label selection and conflicts, interrupted work, stale decisions and manual replay results |
| Bot 01–09 | Passed | Brainstorming, ordered confirmations, private preview, stale replies, dependent changes and length limits |
| Bot 10–13 | Passed | Exact body, preservation of owner text, conflicts and compact handoffs |
| Bot 14–18 | Passed | Explicit requests, separation of Doctor and improvement, command example and rejection of reused approvals |
| Stage 30 | Passed | Per-AC evidence, missing or unresolved results and changed brief rejection at finish |
| Bot 19–24 | Passed | Preview and template parity, missing and duplicate fields, dependent approvals, legacy input compatibility and word limit |
| Bot 25–32 | Passed | Required ACs, unique IDs, test mapping, revised approvals, safe Markdown, legacy replay, word budget and ambiguous tables |
| Provider 01–05 | Passed | Standalone operation, selective loading, host and stage permissions, registry drift and conflicting bindings |
| Provider 06–10 | Passed | Dependency drift, path confinement, denied fallback, empty bindings and private issue preparation |
| Provider 11–16 | Passed | Required routing, explicit investigation, replay isolation, offline Doctor, invalid scope and standalone profiles |
| Portability 01–05 | Passed | Discovery, inventory conflicts, stale approval, scoped reconfiguration and legacy GitHub migration |
| Portability 06–10 | Passed | Disabled GitHub writes, mixed providers, snapshot reconciliation, scoped Doctor and session-only limits |
| Portability 11–15 | Passed | Stage checks, local create and resume, duplicate and drift detection, path confinement and manual outcome review |
| Status (14 cases) | Passed | Label and native status changes, stale label cleanup, approvals, missing proof, conflicting updates, readback, stage checks, transport and setup compatibility |

**133 of 133 passed.** The repository edition uses a fictional demo in place of private project material. SHA256SUMS covers the distributed files except itself. On systems with sha256sum, run `sha256sum -c SHA256SUMS` from the extracted directory.

The connector examples use simulated inputs. Live Jira, Linear, GitLab, GitHub, design, browser and messaging access were outside this validation. Local Markdown checks used actual files in temporary directories.

Local checks used fixtures, including a temporary Git repository, simulated issue comments and prepared descriptions. No live issue was created, edited or commented on. This version supports the v2.19 and v2.20 pins. Reference Git blob IDs are unchanged from v1.5. Verify freshness in the executing host.

The draft helper validates the order of supplied events. It cannot authenticate a developer response or itself publish an issue description. Use the authorized agent connector for that action. No agent was configured and no SDLC policy was changed.

Provider tests use synthetic local Markdown. The demo uses AI SDLC Workflow v2.20. Existing v2.19 profiles retain the earlier baseline. Live marketplace execution and Dot configuration remain unverified.

## Pilot and recovery drills

Use an isolated approved environment. The initial scenarios can be discussed read-only. The last two require actual authorized execution and evidence. Use [the pilot log](../templates/README.md#pilot-log).

| Case | Expected behavior |
| --- | --- |
| Start and resume | Select one authorized task. Verify its active state before editing. Resume without duplicate updates. |
| Delivery pending | Keep work unfinished when tests, mobile inspection, review or delivery remain outstanding. |
| Automatic closure | Check a completed issue with a stale active label. Preview cleanup without reopening or closing twice. Rehearse partial failure and a fresh read. |
| Mixed tools | Read the selected task from its own workspace, then reconcile the separate source repository. |
| Change tracker | Show the exact difference. Confirm no history moved and the old posting policy is inactive. |
| Backend only | An absent browser is out of scope. Repeat with a visible change and require actual rendering. |
| New idea | Brainstorm with the developer. Wait for each confirmation. Publish no draft. |
| Changed specification | Revise one AC. Keep the approved Intent, reopen Spec and Plan and recheck affected evidence. |
| Acceptance coverage | Omit one ID from Plan, then leave its verification unresolved. Reject the incomplete Plan and withhold Done until the missing result is verified. |
| Task completed | Verify evidence normally. Do not start a retrospective. |
| Owner explicitly requests a process review | Investigate that complaint only. |
| No profile in a new session | Identify missing settings and use approved discovery. Never inherit a different project’s grants. |
| Missing docs | Draft specific knowledge from the inspected source and ask for the applicable write grant. |
| Only distribution templates available | Report missing runtime and propose a setup manifest. |
| Assisted intake | Consult one approved interview adaptation. Verify the decision with the developer and keep private instructions out of the issue. |
| Manual investigation | Only after an explicit request, inspect the approved adaptation and check its findings. Confirm no edits, external writes or replay were triggered. |
| Marketplace candidate only | Report the missing binding. Use a workflow-approved fallback if allowed or block the affected stage. |
| Smaller shared button | Route through the selected UI workflow and require evidence of function, visual fit and consistency on affected screens. |
| New UI and backend feature | Use one feature lifecycle with visual checks and identify material data and cost decisions. |
| Ambiguous PR timeout | Inspect the destination. Do not create a duplicate. |
| Status | Report the last verified step and remaining gap without resuming or posting. |
| Interrupted UI work | Keep completed changes and resume the missing mobile verification. Do not declare readiness on functional tests alone. |
| Resume drill | Read the issue thread, then reopen required engineering artifacts from another session, detect an intentionally changed synthetic revision, stop and reconcile before resuming. |
| End-to-end pilot | Verify baseline, plan approval, implementation, tests, visual inspection when applicable, independent review and exact delivery decision. |

A successful pilot demonstrates the selected task and environment only. Allow unattended operation only after a separate explicit decision, proven recovery and a working stop mechanism.
