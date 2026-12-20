# Release validation · AI Agent Operating Kit v1.2

19 December 2026 · Python 3.12 · Local offline test suite

Run `python3 -B -m unittest discover -s validation -v` from the extracted directory. The suite runs the command-line helper in temporary directories with synthetic evidence. No additional packages are needed.

| Group | Result | Checks |
| --- | --- | --- |
| 01–04 | Passed | Internal links, generic initialization, overwrite refusal and incomplete example |
| 05–09 | Passed | Complete synthetic sheet, blank evidence, visual failure, missing independent review and removed check |
| 10–14 | Passed | Changed revision, project, policy and flags, disabled unattended mode |
| 15–19 | Passed | Matching snapshot, changed or missing record, different task and duplicate keys |
| 20–24 | Passed | Layout presence, escaped path, unexpected pin, forbidden merge and chat-only contact |
| Issue 01–06 | Passed | Simulated posting, duplicate refusal, policy, stale draft, edits, untrusted author and competing updates |
| Issue 07–12 | Passed | Wrong target, unsafe mention, missing PR, later decisions, read-only diagnostic and outcome integrity |
| Issue 13–17 | Passed | Pagination, incomplete history, timeout recovery, stale evidence and Doctor independence from task outcomes |
| Issue 18–20 | Passed | Real temporary Git checkout with dirty-tree and broken-link detection, simulated PR receipt and disabled posting |
| Bot 01–09 | Passed | Brainstorming, ordered confirmations, private preview, stale replies, dependent changes and length limits |
| Bot 10–13 | Passed | Exact body, preservation of owner text, conflicts and compact handoffs |
| Bot 14–18 | Passed | Explicit requests, separation of Doctor and improvement, command example and rejection of reused approvals |

**62 of 62 passed.** The repository edition uses a fictional demo in place of private project material. SHA256SUMS covers the distributed files except itself. On systems with sha256sum, run `sha256sum -c SHA256SUMS` from the extracted directory.

Local checks used fixtures, including a temporary Git repository, simulated issue comments and prepared descriptions. No live issue was created, edited or commented on. This version includes reference identifiers for the pinned v2.19 distribution. Verify freshness in the executing host.

The draft helper validates the order of supplied events. It cannot authenticate a developer response or itself publish an issue description. Use the authorized agent connector for that action. No agent was configured and no SDLC policy was changed.
