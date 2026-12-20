# Stage checks

Judge one task and host at a time. Read-only discovery can proceed while other steps are pending. Write an [audit report](../templates/readiness-report.md) and decide the specific next permitted action. A completed form never authorizes a side effect.

| Stage | Required evidence keys and meaning |
| --- | --- |
| plan | **scope** project, request and authority. **instructions** loaded in this session. **knowledge** relevant source check. **workflow** selected available runtime and policy. **requirements** sufficient acceptance criteria or an explicitly bounded discovery brief. |
| build | All plan checks plus **workspace** isolated edits authorized, **records** SDLC engineering artifact location and scoped grant, **checks** test environment available, **plan_approval** exact approved plan and required prior decisions. |
| review | All build checks plus **tests** observed criterion-level results and **independent_review** completed by someone other than the builder. This measures completed review, not permission to request review. |
| deliver | All review checks plus **diff** final scope inspected, **delivery_approval** exact current actions approved, **delivery_access** authorized target and capability confirmed. Verify the actual PR after submission. Tracker comments require their own approval. |
| resume | Plan checks plus **issue_checkpoint** verified GitHub handoff, **recovery** verified live record and approval reconciliation. Then apply the actual next stage. |
| unattended | Plan checks plus **issue_checkpoint**, **recovery**, **persistence**, **pilot**, **schedule_approval** and **stop_conditions**. Require a verified operator, eligible queue, run limits, single active task and kill switch. No auto-approval. |

| Extra scope | When to include |
| --- | --- |
| --ui | Any visible effect. **browser** for rendering, **visual_baseline** from build onward and **function**, **visual_fit**, **consistency**, **visual_review** after build. For a genuinely new surface document why a prior render is absent and provide the workflow-approved substitute. |
| --design | Includes UI. Also require **design_access** and **design_reference** for the selected revision and permissions. |
| --tracker | Always included for GitHub. All stages require **tracker** with current issue and branch reconciliation. A read never proves write access. |
| --notify | If external contact is in scope, require **notification** with verified channel and grant. |

Use PASS only with dated, reproducible evidence. FAIL means observed mismatch, BLOCKED means a dependency prevents progress, PENDING means an agreed action is outstanding and UNVERIFIED means no reliable result. NA needs justification and cannot pass a required row. Record extra workflow-specific checks in the report and apply them even if the helper does not know them.

The helper checks supplied entries only. Maintain the same scope flags across stages and record any approved changes. Rebuild the sheet if revision or context changes, rechecking the affected proof. Keep the original plan revision distinct from the tested change and final diff. Require human inspection of the links, decisions, freshness, reviewer independence and completeness before proceeding.
