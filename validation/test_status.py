"""End-to-end CLI with a simulated GitHub API. Never contact a live tracker."""
import contextlib
import copy
import io
import json
from pathlib import Path
import sys
import tempfile
import unittest
from unittest.mock import patch
from urllib.parse import unquote

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "tools"))
import issue_ops as op
import operate
import setup as onboarding

REV = "a" * 40
REPO = "example/travel-demo"


class Status(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name).resolve()
        self.home = self.root / "private"
        self.cli(operate, "init", self.home, "--template", "demo")
        self.p = operate.config(self.home)[0]
        self.p["task_status"] = dict(mode="github-labels", active="in progress", done="", close=True, actor="bot")
        self.persist()
        self.issue = dict(number=7, state="open", locked=False, comments=0, labels=[{"name": "feature"}],
                          html_url=op.GITHUB + REPO + "/issues/7")
        self.writes = []
        self.actor = "bot"
        self.ignore = False
        self.real_gh = op.gh
        transport = patch.object(op, "gh", side_effect=self.request)
        self.api = transport.start()
        self.addCleanup(transport.stop)

    def persist(self):
        (self.home / operate.PROFILE).write_text(json.dumps(self.p))

    def cli(self, module, *argv):
        out = io.StringIO()
        with patch.object(sys, "argv", ["test", *map(str, argv)]), contextlib.redirect_stdout(out), \
                contextlib.redirect_stderr(io.StringIO()):
            code = module.main()
        return code, out.getvalue()

    def request(self, path, method="GET", body=None, pages=False):
        if method == "GET":
            if path == "user":
                return {"login": self.actor}
            if pages:
                return []
            if "/labels/" in path:
                return {"name": unquote(path.split("/")[-1])}
            return copy.deepcopy(self.issue)
        self.writes.append((method, path, body))
        if self.ignore:
            return {}
        if method == "POST":
            self.issue["labels"].append({"name": body["labels"][0]})
        elif method == "DELETE":
            self.issue["labels"].remove({"name": unquote(path.split("/")[-1])})
        elif method == "PATCH":
            self.assertNotIn("labels", body)
            self.issue.update(body)
            if body.get("status") == "Done":
                self.issue.update(state="closed", state_reason="completed")
        else:
            self.fail(method)
        return {}

    def change(self, event="start", review=None, proof="delivery evidence"):
        args = ["transition", self.home, "--issue", "7", "--rev", REV, "--event", event]
        if event == "finish":
            args.extend(["--evidence", proof])
        if review:
            args.extend(["--approved-id", review, "--approval-ref", "fixture status approval"])
        code, out = self.cli(op, *args)
        self.assertEqual(code, 0)
        return json.loads(out[out.rfind("\n{") + 1:])

    def apply(self, event):
        review = self.change(event)["review_id"]
        self.assertEqual(self.change(event, review)["result"], "VERIFIED")

    def test_label_start_finish_and_duplicate(self):
        self.assertEqual(self.change()["actions"], [["add", "in progress"]])
        self.assertFalse(self.writes)
        self.apply("start")
        self.assertEqual(self.change()["result"], "ALREADY_SYNCED")
        self.apply("finish")
        self.assertEqual(self.change("finish")["result"], "ALREADY_SYNCED")
        self.assertEqual(self.issue["labels"], [{"name": "feature"}])
        self.assertEqual(self.issue["state_reason"], "completed")
        self.assertEqual([m for m, _, _ in self.writes], ["POST", "PATCH", "DELETE"])
        self.assertTrue(self.writes[-1][1].endswith("/labels/in%20progress"))

    def test_closed_still_active(self):
        self.issue.update(state="closed", state_reason="completed")
        self.issue["labels"].append({"name": "in progress"})
        code, out = self.cli(op, "status", self.home, "--issue", "7", "--rev", REV)
        self.assertEqual(code, 0)
        self.assertIn("UNSYNCED", out)
        self.assertFalse(self.writes)
        self.apply("finish")
        self.assertEqual([m for m, _, _ in self.writes], ["DELETE"])

    def test_done_label_without_close(self):
        self.p["task_status"].update(done="done", close=False)
        self.persist()
        self.apply("start")
        self.apply("finish")
        self.assertEqual(self.issue["state"], "open")
        self.assertEqual(self.issue["labels"][-1], {"name": "done"})
        with self.assertRaises(ValueError):
            self.change("start")

    def test_native_issue_status(self):
        self.p["task_status"] = dict(mode="github-status", actor="bot")
        self.persist()
        with self.assertRaises(ValueError):
            self.change()
        self.issue.update(status="Todo")
        self.apply("start")
        self.apply("finish")
        self.assertEqual([data for _, _, data in self.writes], [{"status": "In progress"}, {"status": "Done"}])
        self.assertEqual(self.issue["state"], "closed")

    def test_no_fallback_or_implied_grants(self):
        for mapping in [None, dict(mode="host", field="Board 1/Status", active="Doing", done="Done")]:
            if mapping:
                self.p["task_status"] = mapping
            else:
                del self.p["task_status"]
            self.persist()
            with self.assertRaises(ValueError):
                self.change()
        self.api.assert_not_called()

    def test_unsafe_task(self):
        for update in [dict(locked=True), dict(pull_request={}), dict(number=8),
                       dict(state="closed", state_reason="not_planned"), dict(state="closed", state_reason="duplicate")]:
            with patch.dict(self.issue, update), self.assertRaises(ValueError):
                self.change("finish")
        self.assertFalse(self.writes)

    def test_missing_proof_or_changed_proof(self):
        with self.assertRaises(ValueError):
            self.change("finish", proof="")
        review = self.change("finish")["review_id"]
        with self.assertRaises(ValueError):
            self.change("finish", review, proof="another delivery")
        self.assertFalse(self.writes)

    def test_wrong_writer_or_stale_target(self):
        review = self.change()["review_id"]
        self.actor = "unknown"
        with self.assertRaises(ValueError):
            self.change(review=review)
        self.actor = "bot"
        self.issue["title"] = "Changed"
        with self.assertRaises(ValueError):
            self.change(review=review)
        self.assertFalse(self.writes)

    def test_readback_required(self):
        self.ignore = True
        with self.assertRaisesRegex(ValueError, "readback"):
            self.apply("start")
        self.assertEqual(len(self.writes), 1)

    def test_partial_write_stops(self):
        self.issue["labels"].append({"name": "in progress"})
        def changed(*args, **kwargs):
            result = self.request(*args, **kwargs)
            if self.writes:
                self.issue["title"] = "New owner decision"
            return result
        self.api.side_effect = changed
        with self.assertRaisesRegex(ValueError, "Concurrent"):
            self.apply("finish")
        self.assertEqual(len(self.writes), 1)
        self.api.side_effect = self.request
        self.assertEqual(self.change("finish")["actions"], [["remove", "in progress"]])

    def test_stage_gates(self):
        for stage in ("plan", "build", "deliver", "finish"):
            sheet = self.root / stage
            self.cli(operate, "audit", self.home, sheet, "--stage", stage, "--task", "7", "--rev", REV,
                     "--changed", "ui/Button.tsx")
            rows = operate.read(sheet)["checks"]
            self.assertEqual("status_started" in rows, stage != "plan")
            self.assertEqual("status_completed" in rows, stage == "finish")
            self.assertEqual("delivery_receipt" in rows, stage == "finish")
            self.assertEqual("visual_fit" in rows, stage in ("deliver", "finish"))

    def test_setup_removes_mapping_on_tracker_change(self):
        settings = self.root / "choices"
        settings.write_text(json.dumps({"integrations": {"task_management": {"provider": "jira", "target": "APP"}}}))
        args = [self.home, "--project-root", self.root, "--settings", settings]
        code, out = self.cli(onboarding, "propose", *args)
        self.assertEqual(code, 0)
        proposal = json.loads(out)
        self.assertIsNone(proposal["changes"]["task_status"]["to"])
        self.assertIn("status_gap", proposal)
        self.cli(onboarding, "apply", *args, "--approved-id", proposal["review_id"], "--approval-ref", "test")
        self.assertNotIn("task_status", operate.config(self.home)[0])
        self.api.assert_not_called()


    def test_transport_keeps_status_and_comment_payloads_distinct(self):
        with patch.object(op, "run", return_value="{}") as send:
            for value, expected in [("note", {"body": "note"}), ({"status": "Done"}, {"status": "Done"}),
                                    ({"labels": ["in progress"]}, {"labels": ["in progress"]})]:
                self.real_gh("fixture", "POST", value)
                self.assertEqual(json.loads(send.call_args.args[1]), expected)

    def test_legacy_setup_status_only(self):
        mapping = self.p.pop("task_status")
        self.persist()
        settings = self.root / "choices"
        settings.write_text(json.dumps({"task_status": mapping}))
        args = [self.home, "--project-root", self.root, "--settings", settings]
        code, out = self.cli(onboarding, "propose", *args)
        self.assertEqual(code, 0)
        proposal = json.loads(out)
        self.assertEqual(list(proposal["changes"]), ["task_status"])
        self.cli(onboarding, "apply", *args, "--approved-id", proposal["review_id"], "--approval-ref", "test")
        self.assertEqual(operate.config(self.home)[0], dict(self.p, task_status=mapping))
        self.api.assert_not_called()
