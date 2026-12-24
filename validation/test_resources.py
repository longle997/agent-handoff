"""Resource budget schema, stage gates and approved reconfiguration."""
import argparse
import copy
import json
from pathlib import Path
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
import operate
import setup as botsetup


class Resources(unittest.TestCase):
    def setUp(self):
        self.profile = operate.read(ROOT / "templates/project-profile.yaml")
        self.policy = operate.read(ROOT / "templates/approval-policy.yaml")

    def test_default_and_legacy(self):
        self.assertEqual(set(operate.resource_limits(self.profile).values()), {None})
        self.profile.pop("resource_limits")
        operate.validate(self.profile, self.policy)
        self.assertEqual(set(operate.resource_limits(self.profile).values()), {None})

    def test_partial_and_null(self):
        self.profile["resource_limits"] = {"max_minutes": 30, "max_image_inputs": None}
        operate.validate(self.profile, self.policy)
        limits = operate.resource_limits(self.profile)
        self.assertEqual(limits["max_minutes"], 30)
        self.assertIsNone(limits["max_tokens"])

    def test_reject_invalid_limits(self):
        for bad in (None, [], {"max_tokens": True}, {"max_tokens": 0}, {"max_tokens": -1},
                    {"max_tokens": 1.5}, {"max_tokens": "100"}, {"unexpected": 1}):
            with self.subTest(bad=bad):
                self.profile["resource_limits"] = bad
                with self.assertRaises(ValueError):
                    operate.validate(self.profile, self.policy)

    def test_stage_includes_resource_evidence_and_visual_floor(self):
        for stage in ("plan", "build", "review", "deliver", "finish", "resume", "unattended"):
            self.assertIn("resource_route", operate.required(stage, False, False, False, False))
        light = operate.required("review", False, False, False, False)
        self.assertNotIn("browser", light)
        visual = operate.required("review", True, True, False, False)
        for key in ("browser", "visual_baseline", "function", "visual_fit", "consistency",
                    "affected_screens", "responsive", "visual_review", "design_fidelity",
                    "independent_review"):
            self.assertIn(key, visual)
        self.assertIn("resource_budget", operate.required("unattended", False, False, False, False))

    def test_reconfigure_preserves_settings_and_requires_approval(self):
        with tempfile.TemporaryDirectory() as temp:
            base = Path(temp).resolve()
            private = base / "private"
            private.mkdir()
            app = base / "app"
            app.mkdir()
            self.profile.update(project="Demo", repository=str(app), branch="main", host="Test host")
            self.profile["workflow"]["name"] = "Agent Handoff"
            self.profile["integrations"]["source_control"]["provider"] = "git"
            self.profile["integrations"]["task_management"]["provider"] = "conversation"
            self.profile["resource_limits"] = {"max_minutes": 30, "max_tokens": 100}
            operate.save(private / operate.PROFILE, self.profile)
            operate.save(private / operate.POLICY, self.policy)
            settings = base / "settings.json"
            settings.write_text(json.dumps({"resource_limits": {"max_tokens": None, "max_retries": 2}}))
            args = argparse.Namespace(folder=private, project_root=app, settings=settings,
                                      inventory=None, approved_id="wrong", approval_ref="test approval")
            report, new, _, _ = botsetup.propose(args)
            self.assertEqual(set(report["changes"]), {"resource_limits"})
            self.assertEqual(new["resource_limits"]["max_minutes"], 30)
            self.assertIsNone(new["resource_limits"]["max_tokens"])
            self.assertEqual(new["resource_limits"]["max_retries"], 2)
            with self.assertRaises(ValueError):
                botsetup.apply(args)
            self.assertEqual(operate.config(private)[0], self.profile)
            args.approved_id = report["review_id"]
            botsetup.apply(args)
            self.assertEqual(operate.config(private)[0], new)
            self.assertEqual(operate.read(private / operate.POLICY), self.policy)


if __name__ == "__main__":
    unittest.main()
