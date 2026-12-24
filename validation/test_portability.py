"""Offline acceptance cases. No service, connector, or credential is required."""
import datetime as dt
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
import operate
import integrations as links
import issue_ops


class Portability(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.base = Path(tmp.name).resolve()
        self.app = self.base / "project"
        self.home = self.base / "private"
        self.tasks = self.base / "tasks"
        self.app.mkdir()
        self.tasks.mkdir()
        (self.app / "AGENTS.md").write_text("Read PROJECT-KNOWLEDGE.md")
        (self.app / "PROJECT-KNOWLEDGE.md").write_text("Test project rules")
        self.cfg = {"host": "demo", "branch": "main", "workflow": {"name": "Agent Handoff"},
                    "ui": {"viewports": ["390x844"]}, "integrations": {
                        "source_control": {"provider": "gitlab"},
                        "task_management": {"provider": "jira", "target": "TRIP"}}}
        self.setup = [self.home, "--project-root", self.app, "--settings", self.base / "choices"]
        self.doctor = [self.home, "--project-root", self.app, "--rev", "abc"]
        self.local = [self.home, "--target", "day.md", "--rev", "abc"]
        self.record = dict(done="Added marker", next="Check mobile fit", revision="abc")

    def put(self, name, obj):
        path = self.base / name
        path.write_text(json.dumps(obj))
        return path

    def call(self, script, *argv, code=0, stdin=None):
        result = subprocess.run([sys.executable, "-B", ROOT / "tools" / (script + ".py"), *argv],
                                text=True, capture_output=True, input=stdin, timeout=15)
        self.assertEqual(result.returncode, code, result.stderr + result.stdout)
        return result.stdout

    def propose(self, code=0, extra=()):
        self.put("choices", self.cfg)
        return json.loads(self.call("setup", "propose", *self.setup, *extra, code=code))

    def apply(self, report, code=0, extra=()):
        self.call("setup", "apply", *self.setup, *extra, "--approved-id", report["review_id"],
                  "--approval-ref", "fixture decision", code=code)

    def init(self, mode=None):
        if mode:
            self.cfg["integrations"]["task_management"] = {"provider": mode}
            if mode == links.LOCAL:
                self.cfg["integrations"]["task_management"]["target"] = str(self.tasks)
        self.apply(self.propose())
        return operate.config(self.home)

    def brief(self, target, code=0):
        events = (ROOT / "tools/USAGE.md").read_text().split("```jsonl\n")[1].split("```")[0]
        events = events.replace("example/travel-demo#new", target)
        result = self.call("brief", "--profile", self.home, stdin=events, code=code)
        return json.loads(result.splitlines()[-1])

    def test_discovery_exposes_no_credentials_or_side_effects(self):
        subprocess.run(["git", "init", "-q", self.app], check=True)
        subprocess.run(["git", "-C", self.app, "remote", "add", "origin",
                        "https://user:SECRET@gitlab.com/team/demo.git?hidden"], check=True)
        report = self.propose()
        self.assertNotIn("SECRET", str(report))
        self.assertEqual(report["discovery"]["origin_host"], "gitlab.com")
        self.assertFalse(self.home.exists())
        self.assertEqual(report["changes"][operate.PROFILE]["knowledge"]["index"], "PROJECT-KNOWLEDGE.md")

    def test_ambiguous_inventory_requires_selection(self):
        del self.cfg["integrations"]["task_management"]
        extra = ["--inventory", self.put("list", {"task_management": [
            {"provider": "jira", "target": "TRIP"}, {"provider": "linear", "target": "TEST"}]})]
        self.apply(self.propose(2, extra), 1, extra)
        self.assertFalse(self.home.exists())
        self.put("list", {"task_management": [{"provider": "linear", "target": "TEST"}]})
        self.apply(self.propose(0, extra), 0, extra)
        self.assertEqual(links.tracker(operate.config(self.home)[0])["provider"], "linear")

    def test_stale_proposal(self):
        proposal = self.propose()
        self.put("choices", dict(self.cfg, host="changed"))
        self.apply(proposal, 1)
        self.assertFalse(self.home.exists())

    def test_reconfigure_is_scoped(self):
        p, _ = self.init()
        p["extension"] = "preserve"
        self.put(self.home / operate.PROFILE, p)
        policy = (self.home / operate.POLICY).read_bytes()
        self.cfg = {"integrations": {"task_management": {"provider": "linear", "target": "TEAM"}}}
        proposal = self.propose()
        self.assertEqual(list(proposal["changes"]), ["task_management"])
        self.apply(proposal)
        after, _ = operate.config(self.home)
        self.assertEqual(links.tracker(after)["provider"], "linear")
        p["integrations"]["task_management"] = links.tracker(after)
        self.assertEqual(after, p)
        self.assertEqual((self.home / operate.POLICY).read_bytes(), policy)
        self.assertEqual(self.propose()["files"], [])

    def test_legacy_to_connector_disables_posting(self):
        self.call("operate", "init", self.home, "--template", "demo")
        before = (self.home / operate.PROFILE).read_bytes()
        self.assertEqual(issue_ops.repo_name(operate.config(self.home)[0]), "example/travel-demo")
        self.cfg = {"integrations": {"task_management": {"provider": "jira", "target": "TRIP"}}}
        proposal = self.propose()
        self.assertEqual(before, (self.home / operate.PROFILE).read_bytes())
        self.apply(proposal)
        p, _ = operate.config(self.home)
        self.assertEqual(p["issue"]["write_mode"], "disabled")
        with self.assertRaises(ValueError):
            issue_ops.repo_name(p)

    def test_native_fresh_write_disabled(self):
        self.cfg["integrations"].update(source_control={"provider": "github"},
                                        task_management={"provider": "github-issues", "target": "ex/app"})
        p, _ = self.init()
        self.assertEqual(issue_ops.repo_name(p), "ex/app")
        self.assertEqual(p["issue"]["write_mode"], "disabled")
        self.assertFalse(self.brief("ex/app#new")["published"])

    def test_connector_brief_and_github_isolation(self):
        p, _ = self.init()
        self.assertFalse(self.brief("TRIP#TRIP-7")["published"])
        self.assertIn("rejected", self.brief("OTHER#TRIP-7", code=1))
        with self.assertRaises(ValueError):
            issue_ops.repo_name(p)

    def test_snapshot_recovery_and_drift(self):
        _, fp = self.init()
        data = dict(provider="jira", configuration=fp, target="TRIP#TRIP-7", state="open",
                    complete=True, description="Confirmed", activity=[{"checkpoint": self.record}])
        argv = [self.home, "--target", data["target"], "--rev", "abc", "--snapshot", self.put("snap", data)]
        payload = ["--input", self.put("note", dict(self.record, next="Test translations"))]
        self.assertIn("unsynced", self.call("tasks", "draft", *argv, *payload))
        self.call("tasks", "save", *argv, *payload, code=1)
        data["activity"].append({"decision": "Pause for review"})
        self.put("snap", data)
        self.assertIn("Pause for review", self.call("tasks", "resume", *argv, code=2))
        self.call("tasks", "draft", *argv, *payload, code=1)
        for changed in [dict(complete=False), dict(configuration="stale"), dict(provider="linear")]:
            self.put("snap", dict(data, **changed))
            self.call("tasks", "status", *argv, code=1)

    def test_scoped_doctor(self):
        self.init()
        first = json.loads(self.call("setup", "doctor", *self.doctor, code=2))
        self.assertEqual(first["checks"]["browser"], "OUT_OF_SCOPE")
        self.assertEqual(first["checks"]["host-execution"], "UNVERIFIED")
        self.assertNotIn("resource-budget", first["checks"])
        self.assertEqual(first["checks"]["communication"], "DISABLED")
        row = dict(status="PASS", observed=dt.datetime.now(dt.timezone.utc).isoformat(), proof="test fixture")
        evidence = dict(context=first["context"], probes={k: row for k in first["gaps"]})
        args = [*self.doctor, "--proof", self.put("proof", evidence)]
        self.assertIn("CHECKS_MET", self.call("setup", "doctor", *args))
        for flag in (["--changed", "components/Button.tsx"], ["--ui"], ["--design"], ["--notify"]):
            self.assertIn("HOLD", self.call("setup", "doctor", *args, *flag, code=2))
        (self.app / "PROJECT-KNOWLEDGE.md").write_text("Revised rules")
        self.assertIn("PARTIAL", self.call("setup", "doctor", *args, code=2))
        (self.app / "PROJECT-KNOWLEDGE.md").write_text("Test project rules")
        row["observed"] = "2000-01-01T00:00:00Z"
        self.put("proof", evidence)
        self.assertIn("PARTIAL", self.call("setup", "doctor", *args, code=2))
        profile = operate.read(self.home / operate.PROFILE)
        profile["resource_limits"] = {"max_tokens": 100}
        (self.home / operate.PROFILE).write_text(json.dumps(profile))
        configured = json.loads(self.call("setup", "doctor", *args, code=2))
        self.assertEqual(configured["checks"]["host-execution"], "UNVERIFIED")
        self.assertEqual(configured["checks"]["resource-budget"], "UNVERIFIED")
        self.assertEqual(configured["resource_limits"]["max_tokens"], 100)

    def test_source_graph_configuration_and_doctor(self):
        self.cfg["source_graph_check"] = "optional"
        profile, _ = self.init()
        self.assertEqual(operate.source_graph_check(profile), "optional")
        first = json.loads(self.call("setup", "doctor", *self.doctor, code=2))
        for key in operate.GRAPH_PROBES:
            self.assertEqual(first["checks"][key], "FALLBACK")
            self.assertNotIn(key, first["gaps"])
        row = dict(status="PASS", observed=dt.datetime.now(dt.timezone.utc).isoformat(), proof="fixture")
        proof = dict(context=first["context"], probes={k: row for k in first["gaps"]})
        args = [*self.doctor, "--proof", self.put("proof", proof)]
        self.assertIn("CHECKS_MET", self.call("setup", "doctor", *args))
        self.cfg = {"source_graph_check": "required"}
        change = self.propose()
        self.assertEqual(change["changes"], {"source_graph_check": {"from":"optional","to":"required"}})
        self.apply(change)
        current = json.loads(self.call("setup", "doctor", *args, code=2))
        for key in operate.GRAPH_PROBES:
            self.assertEqual(current["checks"][key], "UNVERIFIED")
            self.assertIn(key, current["gaps"])
        proof = dict(context=current["context"], probes={k: row for k in current["gaps"] if k not in operate.GRAPH_PROBES})
        self.put("proof", proof)
        self.assertIn("PARTIAL", self.call("setup", "doctor", *args, code=2))
        proof["probes"].update({k: row for k in operate.GRAPH_PROBES})
        self.put("proof", proof)
        self.assertIn("CHECKS_MET", self.call("setup", "doctor", *args))
        for invalid in ("auto-build", [], None, True):
            with self.subTest(invalid=invalid), self.assertRaises(ValueError):
                operate.source_graph_check({"source_graph_check": invalid})
        self.assertEqual(operate.source_graph_check({}), "unconfigured")
        self.assertFalse((self.app / "graphify-out").exists())

    def test_conversation_no_recovery_or_save(self):
        self.init(links.CHAT)
        self.assertTrue(self.brief("conversation")["body"].startswith("## Intent"))
        argv = [self.home, "--target", "conversation", "--rev", "abc"]
        self.call("tasks", "resume", *argv, code=2)
        self.call("tasks", "save", *argv, "--input", self.put("note", self.record), code=1)
        self.assertIn("HOLD", self.call("setup", "doctor", *self.doctor, "--resume", code=2))
        self.assertEqual(sorted(x.name for x in self.home.iterdir()), [operate.POLICY, operate.PROFILE])

    def test_conversation_stage_checks(self):
        self.init(links.CHAT)
        for stage in ("build", "resume", "plan"):
            path = self.base / stage
            argv = [self.home, path, "--task", "t", "--rev", "abc", "--stage", stage]
            if stage == "plan":
                argv.append("--files")
            self.call("operate", "audit", *argv)
            sheet = operate.read(path)
            self.assertNotIn("tracker", sheet["checks"])
            for row in sheet["checks"].values():
                row.update(status="PASS", evidence="fixture")
            self.put(path, sheet)
            self.call("operate", "check", *argv, code=0 if stage == "build" else 2)

    def save(self, obj):
        argv = [*self.local, "--input", self.put("input", obj)]
        draft = json.loads(self.call("tasks", "draft", *argv))
        self.call("tasks", "save", *argv, "--approved-id", draft["review_id"], "--approval-ref", "fixture")

    def test_local_reopen_and_duplicate(self):
        self.init(links.LOCAL)
        self.save(self.brief("day.md"))
        self.call("tasks", "resume", *self.local, code=2)
        self.save(self.record)
        self.save(dict(self.record, next="Run tests"))
        result = json.loads(self.call("tasks", "resume", *self.local))
        self.assertEqual(result["last"]["next"], "Run tests")
        self.call("tasks", "resume", *self.local[:-1], "new", code=2)
        self.call("tasks", "draft", *self.local, "--input", self.put("input", self.record), code=1)

    def test_local_stale_approval_and_manual_edits(self):
        self.init(links.LOCAL)
        self.save(self.brief("day.md"))
        argv = [*self.local, "--input", self.put("input", self.record)]
        draft = json.loads(self.call("tasks", "draft", *argv))
        self.call("tasks", "save", *argv, code=1)
        path = self.tasks / "day.md"
        edited = path.read_text().replace("Travelers", "Owner")
        path.write_text(edited)
        self.call("tasks", "save", *argv, "--approved-id", draft["review_id"], "--approval-ref", "fixture", code=1)
        self.assertEqual(path.read_text(), edited)
        self.save(self.record)
        path.write_text(path.read_text().replace("Owner", "Updated"))
        self.call("tasks", "resume", *self.local, code=1)

    def test_local_escape(self):
        self.init(links.LOCAL)
        self.assertIn("rejected", self.brief("../outside.md", 1))
        path = self.tasks / "day.md"
        path.symlink_to(self.app / "AGENTS.md")
        self.call("tasks", "status", *self.local, code=1)

    def test_generic_manual_outcomes(self):
        p, fp = self.init()
        data = dict(repo=p["repository"], host=p["host"], configuration=fp, tasks=[
            dict(target="TRIP#TRIP-7", evidence="fixture", lost_state=False, unauthorized_action=False,
                 false_completion=False, owner_rework=True, duplicate_update=False)])
        result = self.call("issue_ops", "improve", self.home, "--request", "Review rework",
                           "--outcomes", self.put("outcomes", data))
        self.assertEqual(json.loads(result)["counts"]["owner_rework"], 1)
