# Operating Kit v1.2 · the big picture

**The agent coordinates the conversation. GitHub holds the agreed work. Project knowledge explains existing behavior. The SDLC controls implementation and review.**

## When a developer has an idea

1. Discuss the idea and settle the important tradeoff. Create no ticket yet.
2. Confirm one temporary Intent, then the Spec, then the Plan. Show the assembled description and intended destination with the last decision.
3. Publish the three approved sections together in the issue description through the authorized GitHub connector. Preserve existing owner content. Read back the issue and return its link.
4. Use the applicable engineering procedure, approved work scope and required evidence. Check the implementation in context. An approval to publish a brief does not itself start implementation.
5. At a meaningful handoff, leave **Done** and **Next**, with a blocker or one proof link when useful. The next agent reads the issue, recent decisions and live work before resuming.

## Where things belong

| Place | Contents |
| --- | --- |
| Current conversation | Brainstorm and temporary drafts. No separate bot task folder. |
| Private profile | Repository, selected workflow and pin, tool preferences and permissions to verify. |
| GitHub issue description | Short confirmed Intent, Spec and Plan. |
| GitHub issue comments | Short handoff when needed. Human decisions remain visible. |
| Product repository | Source, tests, project knowledge and development conventions. |
| SDLC workspace and PR | Required engineering artifacts, detailed verification, independent review and delivery evidence. |

## Two separate controls

**Setup Doctor** checks current readiness on onboarding, after material environment changes or on request. It never performs a retrospective.

**Continuous improvement** starts only when the developer requests a process review. It investigates one complaint, proposes a change and tests its effect if authorized.

## Example deployment boundary

The demo uses a supervised L2 coordinator. The selected engineering kit is v2.19. Its feature-file requirements and post-delivery tracker policy remain in force. The GitHub connector must have permission for the exact issue action. If publication is blocked, return the prepared brief as UNPUBLISHED and identify the blocker. Do not pretend a profile file changed the live agent, enabled scheduling or updated a repository.
