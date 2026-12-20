# From request to delivery

Read [the GitHub issue protocol](github-issues.md) first. Use an existing issue as the task record. For a new idea use [the three confirmations](idea-to-issue.md) before preparing the issue for creation. Use the confirmed issue as the execution brief.

1. Reconcile unfinished approved work, issue state, other assignees, branch changes and existing submissions. Prefer the owner’s latest explicit priority. Otherwise continue an eligible task already in progress. If none is eligible, stop quietly. Do not turn every open issue into an instruction.
2. Identify the outcome, exclusions, measurable acceptance criteria, dependencies, data exposure and unresolved product decisions. For a material choice, propose a recommendation and its consequence. A detail that can safely be investigated does not need an owner decision.
3. Select one primary workflow. New behavior uses a feature workflow. Keep visual assurance within that lifecycle. A standalone UI repair can use the UI workflow. A defect needs reproduction, cause and regression proof. A refactor needs behavior comparison. A read-only review produces findings only.
4. Use [the selected SDLC](../setup/sdlc-binding.md) for record creation, approval, execution, testing and review. Confirm the actual executing host, active owner, target roots and approved branch. Keep approvals tied to the exact scope and revision. Invalidate changed decisions only where affected.
5. Inspect the rendered result and full affected scope against [acceptance evidence](../templates/verification.md). For v2.19, use at most three automatic correction and review rounds per affected area across build and review combined. Recheck fixes with fresh evidence. Independent review must inspect actual screenshots and the diff. Apply any required owner visual acceptance before delivery.
6. Present verified work, remaining gaps and exact delivery actions. Verify actual remote results after authorized delivery. Keep tracker updates and any external communication separately scoped. Do not merge or push to protected branches. Update affected project knowledge through the applicable process.

## UI example

A request to reduce a button’s size can affect every toolbar using that component. Search imports, alternate markup and global styles. Classify affected, comparison-only and excluded screens. Check label wrapping, keyboard focus, hit area, vertical alignment with inputs, spacing between actions, toolbar overflow and whole-page balance. Compare identical data and states on mobile and desktop. A passing click test does not establish visual fit. Report any inaccessible consumer and isolate shared changes that would cross scope.

## Queue and concurrency

Use one active writer per task. Verify ownership through shared task state before mutation. If the host cannot coordinate concurrent writers, keep the run attended. Never silently claim a ticket or change issue status. For multiple repositories, bind each diff and delivery action to its own root. Do not report aggregate completion when one root is still pending.
