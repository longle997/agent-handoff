# Release validation · Agent Handoff v1.12

Run `python3 -B -m unittest discover -s validation` from a fresh extraction. All 156 offline tests passed. These include 144 existing tests and 12 dispatch tests, including legacy settings, policy revocation, duplicate and conflicting events, interrupted ownership transfer, stale counters, plan and AC drift, completion readback, Doctor gaps and byte parity with the AI SDLC v2.24 gate. Verify `sha256sum -c SHA256SUMS` from the same root.

The tests use temporary local profiles and synthetic observations. No real host automations, tokens, VM lifecycle, tracker writes, review service or product delivery were tested. Verify live permissions, quota evidence, policy revocation, a durable shared claim and a supervised interruption drill before enabling event-driven work. Interactive is the default. Automatic merge and production changes remain disabled.
