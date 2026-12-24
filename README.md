# Agent Handoff · v1.12

Use the [setup prompt](BOT-SETUP.md#connect-a-bot) to discover your tools, review the proposed settings and check readiness. Each project and agent host gets one private profile. Existing GitHub profiles continue to work without conversion.

| Example setup | Code | Confirmed brief and handoffs |
| --- | --- | --- |
| Personal | GitHub | GitHub Issues via the agent or optional GitHub CLI helper |
| Team | GitLab | Jira, Linear or GitLab issues via the host’s authorized connector |
| Offline | Local Git | One Markdown file per task in a chosen directory |
| Discussion | Available project context | Current conversation only. No automatic recovery in another session. |

Choose source control, tasks, design, rendering, files and communications independently. The kit ships no service credentials or third-party clients. [Reconfigure](BOT-SETUP.md#private-configuration) only the tools you want to change. [Setup Doctor](BOT-SETUP.md#setup-doctor) can check a backend task while a missing browser still blocks visual verification.

**Optional autonomous execution.** Interactive remains the default. After the developer confirms Intent, Spec and Plan, the [dispatch procedure](standing-instructions.md#autonomous-execution) can reuse scoped grants for one eligible task, manage a single writer, bound repairs and verify delivery. [Setup Doctor](BOT-SETUP.md#autonomous-setup) checks the required evidence. The [local dispatch helper](tools/USAGE.md#dispatch-an-approved-task) works offline. The host supplies the trigger, trusted measurements, persistent coordination, tracker and engineering operations. No automation is installed or scheduled by setup.

**Keep task status current.** [Configure the tracker once](BOT-SETUP.md#tracker-policy). The agent verifies **In progress** when work starts or resumes and **Done** after delivery. It checks for stale active labels even when a merge closed the issue. Existing profiles need a confirmed mapping and permission for automatic updates. Refresh any copied standing instructions.

**Execution coordination.** Receive the engineering workflow's required capabilities/evidence, verify the selected host, and coordinate any approved budget or pause. The host or its separately authorized controller alone provisions, starts, stops and releases execution infrastructure; Agent Handoff is not a VM or browser lifecycle manager. See [host coordination and budgets](BOT-SETUP.md#execution-host-and-budget-coordination).

**Graph-assisted investigation.** Agent Handoff can check evidence for source graph access, freshness and reusable persistence, without owning or installing an index. The selected engineering workflow chooses Graphify or another approved source-discovery tool, verifies actual source and falls back to direct reads when optional evidence is unavailable. See [source graph readiness](BOT-SETUP.md#source-graph-readiness).

**Start without a registry.** Agent Handoff has built-in brainstorming and developer-requested improvement reviews. To add specialist guidance for either activity, [connect the existing marketplace registry](BOT-SETUP.md#optional-marketplace-assistance). The two choices are independent. Setup never downloads or activates a skill automatically.

**Review a feature** in the [short task example](templates/README.md#example-issue). Intent explains the need. Spec lists acceptance criteria such as **AC-01** with a condition and observable result. Plan names a check for each ID alongside the files, sequence and risks. Track those same IDs through verification and resume. The three confirmations stay separate. For older JSONL sessions see [brief compatibility](tools/USAGE.md#idea-conversation-helper).

## Who owns each decision?

| Source | Responsibility |
| --- | --- |
| Developer | Chooses the outcome, constraints and authorized actions. |
| Agent Handoff | Facilitates decisions, publishes the agreed brief when permitted and recovers progress from the chosen task source. |
| Project knowledge | Explains the product, business rules and project conventions. |
| AI SDLC Workflow or another selected workflow | Selects the lifecycle, gates, required records, evidence and capability for each stage. |
| Approved marketplace skills | Supply specialist methods. Agent Handoff accepts only separately approved, read-only guidance for coordination. |
| Executing host | Provides repository, design, browser and communication access. Its actual results establish what ran. |

## How work moves

```mermaid
flowchart TD
    A["Developer request"] --> B{"What is needed?"}
    B -->|Start| C["Brainstorm and confirm Intent, Spec and Plan"]
    C -->|Publication authorized| D["Selected task record"]
    C -->|Conversation only| E
    B -->|Resume or Status| D
    D --> E["Reconcile decisions, code and SDLC records"]
    E -->|Status| S["Report and stop"]
    E -->|Authorized work| A1["Verify active status"]
    A1 --> F["Engineering workflow selects approved skills"]
    K["Project knowledge"] --> F
    F --> G{"Visible change?"}
    G -->|Yes| H["Verify function, visual fit and consistency"]
    G -->|No| I["Tests and independent review"]
    H --> I
    I -->|In-scope failure| F
    I -->|Verified| J["Deliver within approval"]
    J --> K1["Verify final task status and report"]
```

**Example** — The build passes, but the toolbar still wraps on mobile. [Status](standing-instructions.md#status) reports that gap. [Resume](standing-instructions.md#pause-and-resume) continues the mobile check and any authorized repair. [Verify UI](standing-instructions.md#verify-ui) requires fresh evidence before delivery. A [process review](standing-instructions.md#improvement-on-request) runs only if the developer asks why this keeps happening.

## Find the right section

| Step | Where to go |
| --- | --- |
| 1 | [Connect a bot and set project scope](BOT-SETUP.md#connect-a-bot) |
| 2 | [Locate or generate project knowledge](BOT-SETUP.md#project-knowledge) |
| 3 | [Check the SDLC and marketplace bindings](BOT-SETUP.md#workflow-and-marketplace-skills) |
| 4 | [Run Setup Doctor](BOT-SETUP.md#setup-doctor) |
| 5 | [Rehearse with a fresh session](BOT-SETUP.md#first-run) |
| 6 | [Brainstorm and confirm a short brief](standing-instructions.md#new-ideas) |
| 7 | [Publish or update the task](standing-instructions.md#publish-the-brief) |
| 8 | [Hand off and resume work](standing-instructions.md#pause-and-resume) |
| 9 | [Request an improvement review](standing-instructions.md#improvement-on-request) |
| 10 | [Copy a template](templates/README.md) or [run an optional command](tools/USAGE.md) |

## 11. Validation and readiness

Run `python3 -B -m unittest discover -s validation -v` from the extracted kit. See the [release report and pilot scenarios](validation/VALIDATION-v1.12.md). Use [stage checks](BOT-SETUP.md#stage-checks) for a specific project and host. Offline tests cannot establish service access or grant permissions.

This kit runs no background service. Keep real profiles, credentials and approval evidence outside this repository.
