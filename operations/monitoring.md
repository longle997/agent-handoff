# Progress and stopping rules

Use [the issue](github-issues.md) to continue work across sessions. No routine stage-by-stage log. Write a short handoff only when it helps another agent continue or closes the loop at delivery.

> **Done** — Day picker works at desktop and phone widths.
>
> **Next** — Verify midnight behavior in the destination time zone.

Optionally add one blocker or a link to the evidence. Omit timestamps, repeated requirements, transcripts, file lists and complete test logs. Keep full verification and current revision in the engineering evidence. Surface unresolved failures clearly. Do not simplify testing just because the update is short.

## Before any unattended run

The default policy disables scheduling. An approved future configuration must specify owner, timezone, trigger, task filter, concurrency limit, runtime and cost budget, retry ceiling, contact rule, pause mechanism and recovery location. Confirm that the host enforces those controls. A timer grants no edit or delivery authority. Do not start a second run when ownership is uncertain.

Stop the affected action on an expired approval, incompatible workflow, inaccessible state, repeated unchanged failure, exhausted budget or ambiguous external write. Preserve a handoff and ask a single actionable question. If paused or cancelled, stop new work and leave the workspace recoverable.
