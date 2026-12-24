# Release validation · Agent Handoff v1.11

Adds source graph readiness coordination on top of v1.10. The existing engineering tool profile owns actual graph setup, scope, freshness and approved operations. The optional private source_graph_check field defaults to unconfigured; optional gaps preserve fallback, required graphs add explicit evidence gates. Legacy profiles remain valid; current demo pins the reviewed v2.23 distribution and legacy workflow pins are retained. No new registry, graph installation, runtime execution or infrastructure lifecycle control.

| Offline check | Result |
| --- | --- |
| `python3 -B -m unittest discover -s validation` | 144 tests (140 prior and four new graph configuration/Doctor/readiness tests). |
| Prior features | Acceptance criteria, task statuses, resume, UI coverage, budget checks and approval gates retained. |

Doctor's graph checks validate supplied context-bound attestations; they do not execute Graphify or inspect live graph freshness. The actual engineering workflow must compare current source/provenance at each use. Pilot with one approved code-only graph, known call paths, fresh session, changed/untracked source, missing graph, optional fallback and required hold. No provider-level token savings, graph coverage or persistence is established by offline tests.
