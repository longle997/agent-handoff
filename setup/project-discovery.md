# Project discovery and knowledge creation

Use the project profile to resolve the allowed repository, subprojects and instruction files. For multiple repositories, record each root, revision, dependencies and checks in the report. Use a separate check per root when using the local helper. Do not assume an ignored directory transfers with a clone.

## Discover and create project knowledge

1. **Locate the authoritative sources.** Identify the workspace roots, target revision, applicable instructions and existing knowledge index. Check the project’s own conventions first. Common starting points include `AGENTS.md`, `README.md` and `docs/knowledge/README.md`. Check whether a new agent can actually access them.
2. **Audit coverage.** Compare the documentation with approved decisions, code, schemas, tests and configuration examples. Identify missing, conflicting, stale or inaccessible material. Distinguish approved requirements, observed implementation, tested behavior, inferences and unknowns.
3. **Draft what is missing.** If the project lacks usable documentation, generate a concise, project-specific draft from available evidence. Include concrete rules, examples and links to their sources. A list of proposed filenames is insufficient. For a new project, document confirmed goals and decisions, mark open questions and avoid inventing a stack or implemented behavior.
4. **Save and verify within authority.** Reuse existing paths. If there is no convention, propose the structure below. Follow any required documentation workflow and writing approvals. Without write access, return the draft for review. After an approved save, reopen the index, check its links and verify that a fresh session can find it from the project entry point where possible.

| Suggested file under `docs/knowledge/` | Minimum useful content |
| --- | --- |
| `README.md` | Task-to-document reading guide, evidence sources, revision checked and known gaps |
| `product-overview.md` | Purpose, users, key journeys and scope |
| `business-rules.md` | Domain terms, permissions, validations, exceptions and worked examples |
| `architecture.md` | Components, ownership, dependencies, data flow and important design decisions |
| `data-and-api.md` | Data model, contracts, integrations, error cases and data integrity rules |
| `ui-ux.md` | Shared patterns, approved design references, responsive behavior and accessibility |
| `development-guide.md` and `testing.md` | Local setup, safe test data, runnable commands, expected outcomes and limitations |

Combine or omit sections that do not apply. Keep a single authoritative source for each topic. Link to existing material instead of duplicating it.

**On every task**, open the index, select only the relevant business and technical sections, and verify them against the current revision. For a payment calculation change, for example, read the rounding rules, data contract and relevant tests before editing. Refresh affected knowledge through the approved process when behavior changes. Flag unresolved gaps that could affect correctness.


## Freshness check

Record source revision and knowledge snapshot separately. Compare changed paths for the affected domain, including consumers, tests and migrations. A different commit triggers inspection, not blanket invalidation. Keep supported statements, cite discrepancies and propose targeted corrections. If no trusted baseline exists, use a bounded source review. For governed knowledge writes, follow the bound publication process.

Use [the knowledge starter](../templates/knowledge-index.md) only when needed. When instructions require a workflow-managed index, point it to authoritative project documents through the approved setup instead of creating a second business rulebook.
