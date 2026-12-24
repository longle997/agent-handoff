"""Disposable offline host fixtures. Never treat this data as a live grant."""
import argparse
import hashlib
import json
from pathlib import Path
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
import autonomy
import dispatch
import operate
import setup as botsetup

BRIEF = """## Intent
Validate a date.
## Spec
### Acceptance criteria
| ID | When | Observable result |
| --- | --- | --- |
| AC-01 | Invalid date | Reject the row |
## Plan
Check the date parser.
"""


class Dispatch(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name).resolve()
        self.folder = self.root / "private"
        self.folder.mkdir()
        self.p = operate.read(ROOT / "examples/demo/project-profile.yaml")
        self.rules = dict(mode="autonomous", actor="dev-bot", policy_ref="owner-1", risks=["low"],
                          branch_prefix="feature/", max_retries=2, expires="2099-01-01T00:00:00Z",
                          actions=list(autonomy.ACTIONS))
        self.policy = operate.read(ROOT / "templates/approval-policy.yaml")
        self.policy["automation"] = self.rules
        self.p.update(autonomy_target="L3", task_status=dict(mode="github-labels", actor="dev-bot",
                      active="active", done="done", close=True))
        self.p["issue"].update(write_mode="approved-milestones", trusted_authors=["dev-bot"],
                               milestone_policy="owner-1")
        self.p["workflow"].update(runtime=str(self.root), engineering_files=dict(parent="docs", access="verified"))
        self.save()
        self.brief = self.root / "brief.md"
        self.brief.write_text(BRIEF)
        self.plan = self.root / "plan.md"
        self.plan.write_bytes(b"<!-- PLAN-CONTRACT-START -->\ncontract\n<!-- PLAN-CONTRACT-END -->\n")
        self.g = dict(project=self.p["project"], actor="dev-bot", policy_ref="owner-1", task="example/travel-demo#12",
                      repository=self.p["repository"], configuration=operate.config(self.folder)[1],
                      workflow_pin=self.p["workflow"]["pin"], base="main", branch="feature/T-12",
                      base_revision="current", risk="low", ui="U0", paths=["src/date.py"], plan=operate.digest(b"contract\n"),
                      brief=operate.digest(self.brief.read_bytes()), approval_ref="grant-1", acs=["AC-01"],
                      checks=["unit"], actions=list(autonomy.ACTIONS))
        self.f = dict(self.g, human_gates_met=True, doctor_ref="drill1", approved=True,
                      approved_sections=["intent", "spec", "plan"], current=True, eligible=True,
                      dependencies_ready=True, doctor_ready=True, budget_ok=True, ordinary_change=True,
                      branch_safe=True, reconciled=True, no_pending_write=True, running_allowed=True,
                      owner="dev-bot", stage="ready", active_verified=True, retries=0, trigger="event",
                      tracker_scope_verified=True, tracker_action_ref="status1", event="ready", event_ref="event-1",
                      writer="run1", unclaimed=True)

    def save(self):
        for name, data in [(operate.PROFILE, self.p), (operate.POLICY, self.policy)]:
            (self.folder / name).write_text(json.dumps(data))

    def run_event(self, action="claim", release=False):
        result = dispatch.evaluate(self.folder, self.g, self.f, action, self.brief, self.plan)
        return dispatch.reserve(self.folder, result, self.f, release)

    def claim(self):
        self.f["claim_ref"] = self.run_event()["claim_ref"]

    def test_contract_parity(self):
        data = (ROOT / "tools/autonomy.py").read_bytes()
        manifest = operate.read(ROOT / "validation/runtime-v2.24.json")
        self.assertEqual(hashlib.sha1(b"blob %d\0" % len(data) + data).hexdigest(),
                         manifest[".agents/workflow/autonomy.py"])

    def test_legacy_and_interactive(self):
        del self.policy["automation"]
        self.save()
        self.assertEqual(operate.automation(self.folder), {"mode":"interactive"})
        with self.assertRaises(ValueError):
            self.run_event()
        self.assertFalse((self.folder / "dispatch.json").exists())

    def test_duplicate_and_competing_events(self):
        self.claim()
        with self.assertRaisesRegex(ValueError, "Duplicate"):
            self.run_event()
        self.f.update(event_ref="event-2")
        with self.assertRaisesRegex(ValueError, "Writer"):
            self.run_event()

    def test_contention(self):
        (self.folder / ".dispatch.lock").touch()
        with self.assertRaises(FileExistsError):
            self.run_event()

    def test_plan_contract_and_brief(self):
        self.plan.write_bytes(self.plan.read_bytes() + b"journal\n")
        self.claim()
        self.plan.write_bytes(self.plan.read_bytes().replace(b"contract", b"drift"))
        with self.assertRaises(ValueError):
            self.run_event("activate")
        self.brief.write_text(BRIEF.replace("AC-01", "AC-02"))
        with self.assertRaisesRegex(ValueError, "AC drift"):
            self.run_event("activate")

    def test_claim_recovery(self):
        self.claim()
        self.run_event("activate")
        self.f.update(stage="in_progress", event="work", writer="run2")
        with self.assertRaises(ValueError):
            self.run_event("build")
        self.f.update(event="resume", checkpoint_ref="CP-13", previous_writer="run1", previous_writer_stopped=True)
        self.run_event("resume")
        self.f["event"] = "work"
        self.run_event("build")

    def test_grant_expansion_during_resume(self):
        self.claim()
        self.g["paths"].append("src/extra.py")
        with self.assertRaisesRegex(ValueError, "Task scope changed"):
            self.run_event("activate")

    def test_budget(self):
        self.claim()
        self.f.update(stage="verification", event="ci", repairable=True, failure_ref="test-1")
        self.assertEqual(self.run_event("repair")["retries"], 1)
        self.f.update(event_ref="ci-2")
        with self.assertRaisesRegex(ValueError, "counter"):
            self.run_event("repair")
        self.f.update(retries=1)
        self.assertEqual(self.run_event("repair")["retries"], 2)
        self.f.update(event_ref="ci-3", retries=2)
        with self.assertRaisesRegex(ValueError, "Repair unavailable"):
            self.run_event("repair")

    def test_scope(self):
        for change in (dict(trigger="schedule"), dict(paths=["src/other.py"]), dict(approved=False),
                       dict(dependencies_ready=False), dict(doctor_ready=False)):
            with self.assertRaises(ValueError):
                dispatch.evaluate(self.folder, self.g, dict(self.f, **change), "claim", self.brief, self.plan)

    def test_policy_revocation(self):
        self.claim()
        self.rules["actor"] = "other"
        self.save()
        with self.assertRaises(ValueError):
            self.run_event("activate")

    def test_done_readback(self):
        self.claim()
        self.f.update(event="merged", stage="in_review", snapshot="tree", delivery_scope_verified=True,
                      action_ref="delivery", done_verified=False,
                      proof=dict(snapshot="tree", reviewer="reviewer", independent=True, unresolved=[],
                                 results={k: dict(status="PASS", ref="proof/"+k) for k in
                                          ("unit", "AC-01", "independent_review", "diff_review", "pr",
                                           "required_ci", "merged", "delivery_verified")}))
        self.run_event("finish")
        self.f.update(event_ref="duplicate-merge")
        with self.assertRaisesRegex(ValueError, "Reconcile pending completion"):
            self.run_event("finish")
        with self.assertRaises(ValueError):
            self.run_event("finish", release=True)
        self.f.update(done_verified=True, done_receipt="readback")
        self.assertEqual(self.run_event("finish", release=True)["decision"], "released")
        self.f.update(stage="ready", event="ready", event_ref="event-late")
        with self.assertRaisesRegex(ValueError, "already delivered"):
            self.run_event()

    def test_doctor_demands_host_evidence(self):
        args = argparse.Namespace(folder=self.folder, project_root=self.root, need=[], changed=[],
                                  ui=False, design=False, notify=False, rev="head", proof=None, resume=False)
        result = botsetup.doctor(args)
        for key in operate.AUTO_PROBES:
            self.assertIn(key, result["gaps"])
        self.p["autonomy_target"] = "L2"
        self.save()
        self.assertEqual(botsetup.doctor(args)["verdict"], "HOLD")
