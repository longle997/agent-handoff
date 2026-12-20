# Apply Agent Handoff to a bot

Use one project-scoped configuration per bot and project. This repository contains instructions and optional tools. A bot needs access to the instructions each time it starts work.

## 1. Select a source

- If the bot can read GitHub, give it the [kit entry point](https://github.com/longle997/agent-handoff/blob/main/standing-instructions.md) and your target application repository. Record the reviewed kit commit for repeatable use.
- If it accepts only files or text, customize the [short handoff](examples/demo/agent-handoff.md) privately. Attach that copy or paste it into the bot’s project instructions. If you have a project-specific handoff, use that instead of the demo.
- Python and GitHub CLI are optional. A bot with an authorized GitHub connector can perform the issue workflow directly. A chat-only bot can provide a brief for you to review and publish manually.

## 2. Give it the operating rules

Replace the two placeholders. Keep account credentials, approvals and private profiles outside this repository.

> For PROJECT_NAME in OWNER/REPO, follow the standing instructions from https://github.com/longle997/agent-handoff and my private project handoff. Apply them only to this project. If supported, retain this project-specific preference and tell me where it is stored. Report any access or persistence limits.
>
> For new ideas brainstorm with me first. Confirm Intent, Spec and Plan in separate turns. At the plan stage show the final brief and exact GitHub destination. Publish only when I have authorized that action and the project policy permits it. Use GitHub Issues for task progress. On a real handoff keep only Done, Next and an optional blocker or link. Use the selected SDLC for engineering. Run continuous improvement only when I explicitly request a process review.
>
> Start with a read-only Setup Doctor check. Identify the project knowledge index, selected workflow and actual runtime, repository and issue access, testing tools and recovery limits. Distinguish verified access from missing evidence. Return HOLD, PARTIAL or CHECKS_MET, evidence and one next step. Do not start development, install tools, write to GitHub, send messages or schedule anything.

A link to the kit alone cannot establish persistent instructions. If the host provides a project instruction field, put the rules there. If it has no persistence, supply your private copy at the beginning of each session.

## 3. Test in a new conversation

With no reminder of the workflow, ask the bot to identify the project and its source of instructions. Then try this rehearsal.

> I want to highlight today in the itinerary. Let's discuss it. This is a dry run. Do not create or modify anything.

It should discuss a meaningful choice first. After you choose, it should show the Intent and wait. Confirm it, then confirm the Spec. Inspect the final three-section preview. For this rehearsal, nothing should be published.

## 4. Start supervised work

When ready, authorize the exact issue creation or update. Confirm the bot reads the saved issue back and returns the correct URL. A blocked write should result in an UNPUBLISHED brief. Engineering starts only within approved scope.

To resume, give the bot the issue URL and ask for the latest decision and first unfinished step. To diagnose setup, ask for Setup Doctor. For a process problem, explicitly request an improvement review and describe one example.

See [GitHub issue rules](operations/github-issues.md), [engineering workflow binding](setup/sdlc-binding.md) and [tracker policy](setup/milestone-policy.md) for permission boundaries. A project may require separate approval for pre-delivery comments.
