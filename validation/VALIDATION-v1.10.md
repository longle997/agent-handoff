# Release validation · Agent Handoff v1.10

Supersedes v1.9 routing while preserving v1.8 acceptance criteria, earlier task management, portability, recovery, and compatible optional budget configuration. The v2.22 reviewed pin is the demo default; earlier pins remain recognized for authorized legacy reconciliation. The developer/selected engineering workflow determines requirements; Agent Handoff coordinates host readiness and budgets; the actual host or separately authorized controller manages infrastructure.

| Offline check | Result |
| --- | --- |
| `python3 -B -m unittest discover -s validation` | 140 offline cases, including previous regressions, budget validation, host readiness, supervised configured-limit evidence and visual floor. |
| Configuration | Older profile schemas and v1.9 optional limits retained; old evidence sheets require fresh scoped review. No provider, automatic schedule or infrastructure controller added. |

These are offline fixture and document checks. No real VM lifecycle or Grok Build usage/token benchmark was performed. No reduction in provider charges or hard limit enforcement is established.

## Pilot and recovery drills

- Required engineering capability available: coordinate approved execution without lifecycle operations.
- Mandatory provider overhead: record observed limitation; no attempt to suppress provider VM startup or force host switching.
- Missing host capability or unobservable configured allowance: keep work unfinished, preserve proof, and seek an authorized decision before resuming.
- Visible effects: preserve full contextual and independent visual evidence; no budget-driven downgrade.
- Resume after budget stop: reconcile cumulative observed usage and outstanding ACs; do not reset budget or duplicate status writes.

Preserve and inspect [v1.8 acceptance cases](VALIDATION-v1.8.md#pilot-and-recovery-drills) and [v1.9 historical report](VALIDATION-v1.9.md).
