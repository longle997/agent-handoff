# Release validation · Agent Handoff v1.9

Resource-aware coordination extends the existing v1.8 acceptance criteria release. No new task database, scheduler, provider or authorization. Resource limits are optional; legacy profiles remain valid.

Run `python3 -B -m unittest discover -s validation -v` in the extracted kit. The suite is offline and uses temporary fixtures.

| Group | Result |
| --- | --- |
| Existing v1.8 suite | 133 regression cases (including AC mapping, task status, portability, recovery, UI checks and explicit improvement). |
| Resource policy | 6 new cases (default/legacy, partial/null, invalid limits, stage/UI requirements, reviewed private configuration changes, blocked route evidence). |

**139 of 139 offline tests passed.** The v2.21 manifest pins the reviewed engineering release; v2.19 and v2.20 remain supported. The evidence helpers validate supplied data; no provider billing meter or actual execution controller is added. No live Grok Build session, real browser/rendering test, or usage benchmark was run. No token savings are claimed. Verify host limits, actual tool routing and outstanding evidence before unattended execution.

## Pilot and recovery drills

Run only under approved isolated conditions with a known task and current workflow pin. Compare the same baseline/model/host/inputs with and without the new policy. Record observed environment starts, browser calls, images actually delivered to models, token totals where available, elapsed execution, failed checks and coverage; missing metrics are UNKNOWN. Verify no regression to functionality, contextual visual fit, consistency, independent review, approved gates, AC evidence or status.

- Nonvisual task: no avoidable graphical setup or image calls; mandatory host overhead reported.
- UI task: assertions for function; actual contextual before/after evidence for target and affected consumers; independent reviewer checks images.
- Interrupted or exhausted budget: task remains unfinished with Done/Next, outstanding ACs, current evidence and usage/remaining allowance; reconcile instead of restarting.
- Missing or unobservable configured limit: stop affected work and obtain authorization; never lower required proof or mark Done.

For earlier acceptance cases see [v1.8](VALIDATION-v1.8.md#pilot-and-recovery-drills).
