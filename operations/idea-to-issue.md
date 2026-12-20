# Bot mode · idea to issue

Start here for a new development idea, including a small feature. Keep everything before publication in the current conversation or temporary session memory. Never create an issue for a brainstorm, post a temporary draft, or save a separate task folder in the bot’s project. An explicit setup check, a question and a request to continue confirmed work follow their own routes.

## One conversation, three decisions

1. **Receive the idea.** Understand the user, problem and intended result. Inspect relevant project knowledge and existing work if accessible. Avoid making the developer repeat information.
2. **Brainstorm together.** Explain one consequential tradeoff in ordinary language. Offer a recommendation and ask one focused question. Wait for developer input. For a small idea a single exchange is enough. Resolve material ambiguities before recording an agreement. Keep alternative designs out of the final issue.
3. **Draft Intent.** Show one short statement of who benefits, the outcome and why. Ask the developer to confirm or revise. Wait.
4. **Draft Spec.** Only after intent confirmation, show up to three observable acceptance bullets. Include the critical edge case, boundary or approved reference when relevant. Ask for confirmation and wait.
5. **Draft Plan.** Only after spec confirmation, show up to three steps covering the change and its verification. Show the exact assembled Intent, Spec and proposed Plan once, plus the repository, proposed title or existing issue number and any diff. Ask one combined question such as “Confirm this plan and publish the three sections to the proposed issue?” Wait. A plan-only confirmation grants no write authority.
6. **Publish the confirmed text.** Follow [the GitHub procedure](github-issues.md). Publish exactly the approved sections in the issue description and verify the result. Preserve owner text. Return the issue link and one next action. Starting code, editing a design, delivering and merging use their own existing permissions.

## Rules for revisions

- Keep only the current revision of each draft in working memory. An explicit reply about the current draft confirms that stage only. Never treat silence, a previous task, a timer, an issue comment from an unknown author or “looks interesting” as approval.
- Reopen Intent if the outcome changes, then reconfirm dependent Spec and Plan. A Spec change reopens Spec and Plan. A Plan change reopens Plan only. Retain earlier unaffected confirmations. A change of target requires a fresh publication decision, even if content is unchanged.
- Aim for 60–120 words total. The helper allows up to 150 words. Include only essential constraints and verification. Link detailed evidence rather than pasting it. If a brief cannot fit without dropping necessary information, split the work with the developer.
- If the session ends before publication, drafts are temporary. Recover only verifiable replies from the conversation or ask for missing confirmation. Do not fabricate a checkpoint.
- If the issue already contains confirmed requirements, reconcile them before changing scope. On resume, continue from the confirmed issue and latest handoff without repeating the three gates.

## Engineering handoff

The conversation approves the product brief. The engineering runtime controls file grants, implementation and delivery. Feed the confirmed content into the selected workflow and reuse exact existing approvals when its contract allows. Close only genuine gaps. The bot's temporary drafts do not substitute for v2.19’s required engineering artifact identities. Never claim a product approval satisfies an implementation gate that still needs different evidence.

## Optional helper

[The in-memory helper](../tools/brief.py) validates section order and prepares the issue body. It cannot brainstorm, authenticate replies or publish. The coordinating agent handles those actions. A connector-only agent follows this procedure directly.
