"""Agent Handoff host simulation, using inert temporary adapters only."""
import contextlib
import io
import json
from pathlib import Path
import subprocess
import sys
import tempfile
from types import SimpleNamespace
import unittest
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
import brief
import issue_ops
import operate
import providers


class ProviderTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.folder = Path(tmp.name) / "private"
        self.home = Path(tmp.name) / "runtime"
        self.app = Path(tmp.name) / "project"
        self.app.mkdir()
        self.args = SimpleNamespace(runtime_root=self.home, project_root=self.app, assist=True)
        self.registry = self.home / ".agents/providers.json"
        self.registry.parent.mkdir(parents=True)
        with contextlib.redirect_stdout(io.StringIO()):
            operate.init(SimpleNamespace(folder=self.folder, template="demo"))
        self.profile = operate.config(self.folder)[0]
        self.profile["workflow"]["runtime"] = str(self.home)
        self.policy = self.profile["coordination"] = dict(
            environment="test", host_version="1", brainstorm="optional", improve="required")
        self.idea = self.binding("brainstorm", "brainstorm", "Ask about a missing boundary.")
        self.debug = self.binding("debug", "improve", "Check the evidence for a counterexample.")
        self.bindings = [self.idea, self.debug]
        self.install()

    def binding(self, capability, stage, guidance):
        entry = ".agents/" + capability + "-source.md"
        adapter = ".agents/" + capability + "-adapter.md"
        (self.home / entry).write_text("PRIVATE SOURCE", encoding="utf-8")
        (self.home / adapter).write_text(guidance, encoding="utf-8")
        return dict(capability=capability, host=self.profile["host"], host_version="1",
                    root_scope=str(self.app.resolve()), environment="test", mode="adapted",
                    status="READY", approval_ref="fixture-stage-grant", revision="a"*40,
                    source_url="https://example.invalid/fixture", license="fixture",
                    canonical_entry=entry, content_identity=operate.digest(b"PRIVATE SOURCE"),
                    dependency_entries=[adapter], dependency_identities={adapter: operate.digest(guidance.encode())},
                    adapter_path=adapter, allowed_operations=["agent-handoff:" + stage],
                    denied_operations=["write", "network"], smoke_evidence="fixture-trial",
                    fallback="builtin", update_source={"tracking_policy":"pinned-only"})

    def install(self):
        self.registry.write_text(json.dumps({"schema_version":1, "bindings":self.bindings}), encoding="utf-8")
        self.policy["registry_sha256"] = operate.digest(self.registry.read_bytes())
        (self.folder / operate.PROFILE).write_text(json.dumps(self.profile), encoding="utf-8")

    def route(self, stage="brainstorm"):
        return providers.resolve(self.profile, stage, self.args)

    def command(self, tool, *args, input_data=None, code=0):
        result = subprocess.run([sys.executable, "-B", str(ROOT / "tools" / tool), *map(str,args)],
                                capture_output=True, text=True, input=input_data, cwd=self.app)
        self.assertEqual(result.returncode, code, result.stderr + result.stdout)
        self.assertNotIn("Traceback", result.stderr)
        return result.stdout

    def test_01_standalone_and_lightweight_do_not_load(self):
        with patch.object(providers, "local_bytes", side_effect=AssertionError()):
            self.assertEqual(providers.resolve({}, "brainstorm", self.args)["route"], "BUILTIN")
            self.args.assist = False
            self.assertEqual(self.route()["route"], "BUILTIN")
            self.assertEqual(providers.resolve({}, "improve", self.args)["route"], "BUILTIN")

    def test_02_one_stage_one_adapter(self):
        (self.home / self.debug["adapter_path"]).unlink()
        result = self.route()
        self.assertEqual(result["route"], "ADAPTED")
        self.assertIn("missing boundary", result["instructions"])
        self.assertNotIn("PRIVATE SOURCE", json.dumps(result))
        self.assertEqual(self.route("improve")["route"], "BLOCKED")

    def test_03_different_scope(self):
        for key in ("host", "host_version", "environment", "root_scope", "capability"):
            with self.subTest(key=key), patch.dict(self.debug, {key:"other"}):
                self.install()
                self.assertEqual(self.route("improve")["route"], "BLOCKED")

    def test_04_unapproved_binding(self):
        for key, val in (("approval_ref",""), ("smoke_evidence","pending"), ("revision","main"),
                         ("status","PENDING"), ("mode","native"), ("allowed_operations",["debug"]),
                         ("denied_operations",["agent-handoff:improve"]), ("denied_operations", ["debug"]),
                         ("license",None)):
            with self.subTest(key=key), patch.dict(self.debug, {key:val}):
                self.install()
                self.assertEqual(self.route("improve")["route"], "BLOCKED")

    def test_05_registry_drift_and_duplicate_scope(self):
        self.registry.write_text("{}")
        self.assertEqual(self.route()["route"], "FALLBACK")
        self.assertEqual(self.route("improve")["route"], "BLOCKED")
        self.bindings.extend([self.idea, self.debug])
        self.install()
        self.assertEqual(self.route()["route"], "BLOCKED")
        self.assertEqual(self.route("improve")["route"], "BLOCKED")

    def test_06_dependency_or_adapter_drift(self):
        dependency = ".agents/companion.md"
        (self.home / dependency).write_text("fixture")
        self.debug["dependency_entries"].append(dependency)
        self.debug["dependency_identities"][dependency] = operate.digest(b"fixture")
        self.install()
        self.assertEqual(self.route("improve")["route"], "ADAPTED")
        for file in (self.debug["canonical_entry"], self.debug["adapter_path"], dependency):
            path = self.home / file
            saved = path.read_bytes()
            path.write_text("changed")
            self.assertEqual(self.route("improve")["route"], "BLOCKED")
            path.write_bytes(saved)

    def test_07_escaped_or_untracked_adapter(self):
        for path in (".agents/../escape.md", "/outside.md", ".agents/not-approved.md"):
            self.debug["adapter_path"] = path
            self.install()
            self.assertEqual(self.route("improve")["route"], "BLOCKED")
        link = self.home / self.idea["adapter_path"]
        outside = self.home.parent / "outside.md"
        link.rename(outside)
        link.symlink_to(outside)
        self.assertEqual(self.route()["route"], "FALLBACK")

    def test_08_no_fallback_override(self):
        self.idea.update(fallback="blocked", status="PENDING")
        self.install()
        self.assertEqual(self.route()["route"], "BLOCKED")

    def test_09_candidates_are_never_bindings(self):
        self.bindings.clear()
        self.install()
        self.assertEqual(self.route()["route"], "FALLBACK")
        self.assertEqual(self.route("improve")["route"], "BLOCKED")

    def test_10_brief_output_is_private(self):
        sample = (ROOT/"tools/USAGE.md").read_text(encoding="utf-8").split("```jsonl\n")[1].split("```")[0]
        lines = self.command("brief.py", "--profile", self.folder, "--project-root", self.app,
                             "--runtime-root", self.home, "--assist", input_data=sample).splitlines()
        self.assertEqual(json.loads(lines[0])["assistance"]["route"], "ADAPTED")
        self.assertFalse(any("missing boundary" in line or "assistance" in line for line in lines[1:]))
        self.assertFalse(json.loads(lines[-1])["published"])

    def test_11_required_stage_cannot_be_skipped(self):
        self.policy["brainstorm"] = "required"
        self.args.assist = False
        self.assertEqual(self.route()["route"], "ADAPTED")
        self.registry.unlink()
        session = brief.Brief(self.profile, self.args)
        with self.assertRaisesRegex(ValueError, "blocked"):
            session.apply("idea", text="Weather")
        self.assertIsNone(session.idea)

    def test_12_investigate_only_after_request(self):
        args = ("improve", self.folder, "--project-root", self.app, "--runtime-root", self.home)
        self.command("issue_ops.py", *args, "--request", " ", code=1)
        result = json.loads(self.command("issue_ops.py", *args, "--request", "Inspect repeated failures"))
        self.assertEqual(result["assistance"]["capability"], "debug")
        self.assertIn("counterexample", result["assistance"]["instructions"])
        self.registry.unlink()
        blocked = json.loads(self.command("issue_ops.py", *args, "--request", "Investigate", code=2))
        self.assertEqual(blocked["assistance"]["route"], "BLOCKED")

    def test_13_replay_never_invokes_investigation(self):
        with patch.object(providers, "resolve", side_effect=AssertionError()):
            with contextlib.redirect_stdout(io.StringIO()):
                issue_ops.improve(SimpleNamespace(request="Measure", replay=["PASS","PASS"],
                    evidence="fixture", outcomes=None), self.profile, "fixture")

    def test_14_doctor_does_not_disclose_or_run_skills(self):
        args = ("doctor", self.folder, "--coordination-only", "--project-root", self.app,
                "--runtime-root", self.home)
        output = self.command("issue_ops.py", *args)
        self.assertNotIn("instructions", output)
        self.assertEqual(json.loads(output)["verdict"], "CHECKS_MET")
        self.idea["status"] = "PENDING"
        self.install()
        self.assertEqual(json.loads(self.command("issue_ops.py", *args, code=2))["verdict"], "PARTIAL")
        self.registry.unlink()
        self.assertEqual(json.loads(self.command("issue_ops.py", *args, code=2))["verdict"], "HOLD")

    def test_15_bad_scope_or_policy(self):
        self.args.runtime_root = self.app
        self.assertEqual(self.route("improve")["route"], "BLOCKED")
        self.policy["improve"] = "typo"
        with self.assertRaises(ValueError):
            self.route("improve")

    def test_16_minimal_no_workflow_doctor(self):
        profile = self.folder / operate.PROFILE
        profile.write_bytes((ROOT / "templates" / operate.PROFILE).read_bytes())
        output = self.command("issue_ops.py", "doctor", self.folder, "--coordination-only")
        self.assertEqual([r["route"] for r in json.loads(output)["routes"]], ["BUILTIN", "BUILTIN"])
        result = self.command("issue_ops.py", "improve", self.folder, "--request", "Review a missed step")
        self.assertEqual(json.loads(result)["assistance"]["route"], "BUILTIN")


if __name__ == "__main__":
    unittest.main()
