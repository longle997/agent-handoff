import contextlib
import io
import sys
import unittest
import tempfile
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import patch
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"tools"))
import issue_ops as op
import operate as core

REPO="example/travel-demo"
URL=op.GITHUB+REPO+"/issues/7"
REV="a"*40
NOW="2026-12-19T00:00:00Z"

class Tests(unittest.TestCase):
    def setUp(self):
        tmp=tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.folder=Path(tmp.name)/"profile"
        with contextlib.redirect_stdout(io.StringIO()):
            core.init(SimpleNamespace(folder=self.folder,template="demo"))
        self.p,self.fp=core.config(self.folder)
        self.p["issue"].update(trusted_authors=["demo"],write_mode="approved-milestones",milestone_policy="fixture grant")
        self.snap={"issue":{"number":7,"html_url":URL,"state":"open","comments":0,"updated_at":NOW},"comments":[]}
        self.args=SimpleNamespace(folder=self.folder,command="post",issue=7,rev=REV,phase="building",summary="Demo",
              evidence="fixture test",next_action="check",approval_ref="fixture",snapshot=None,
              project_root=None,runtime_root=None,ui=True,resume=False,proof=None,outcomes=None)
        self.body=op.render(REPO,7,0,"building",REV,"Demo","fixture test","check")
        self.args.approved_id=op.token(self.snap,self.body,self.fp)
        self.calls=[]

    def add(self,body):
        n=1+len(self.snap["comments"])
        row={"id":n,"user":{"login":"demo"},"created_at":NOW,"updated_at":NOW,
             "html_url":URL+"#issuecomment-"+str(n),"body":body}
        self.snap["comments"].append(row)
        self.snap["issue"]["comments"]=n
        return row

    def fake(self,path,method="GET",body=None,pages=False):
        self.calls.append(method)
        if path=="user":return {"login":"demo"}
        if method=="POST":return self.add(body)
        if pages:return self.snap["comments"]
        return self.snap["issue"]

    def execute(self):
        with patch.object(op,"gh",side_effect=self.fake),contextlib.redirect_stdout(io.StringIO()):
            return op.checkpoint(self.args,self.p,self.fp,self.snap,REPO)

    def doctor(self):
        stream=io.StringIO()
        with patch.object(op,"gh",side_effect=self.fake),contextlib.redirect_stdout(stream):
            op.doctor(self.args,self.p,self.fp)
        return op.json.loads(stream.getvalue())

    def test_01_verified_roundtrip_and_duplicate(self):
        self.assertEqual(self.execute(),0)
        self.assertEqual(self.execute(),0)
        self.assertEqual(self.calls.count("POST"),1)
        self.args.command="resume"
        self.assertEqual(self.execute(),0)

    def test_02_delivery_only(self):
        self.p["issue"]["write_mode"]="delivery-only"
        with self.assertRaises(ValueError):self.execute()
        self.assertNotIn("POST",self.calls)

    def test_03_stale_review(self):
        self.add("new owner comment")
        with self.assertRaises(ValueError):self.execute()
        self.assertNotIn("POST",self.calls)

    def test_04_edited(self):
        self.add(self.body)["updated_at"]="changed"
        with self.assertRaises(ValueError):self.execute()

    def test_05_untrusted(self):
        self.add(self.body)["user"]["login"]="other"
        with self.assertRaises(ValueError):self.execute()

    def test_06_fork(self):
        self.add(self.body)
        self.add(self.body)
        with self.assertRaises(ValueError):self.execute()

    def test_07_wrong_issue(self):
        self.snap["issue"]["number"]=8
        with self.assertRaises(ValueError):self.execute()

    def test_08_no_mentions(self):
        self.args.summary="@owner"
        with self.assertRaises(ValueError):self.execute()

    def test_09_delivery_needs_pr(self):
        self.args.phase="delivered"
        with self.assertRaises(ValueError):self.execute()

    def test_10_later_decision(self):
        self.add(self.body)
        self.add("Changed the design")
        self.args.command="resume"
        self.assertEqual(self.execute(),2)

    def test_11_hold(self):
        self.assertEqual(self.doctor()["verdict"],"HOLD")
        self.assertNotIn("POST",self.calls)

    def test_12_outcome(self):
        ctx=self.doctor()["context"]
        case={"number":7,"evidence":URL+"#issuecomment-22","lost_state":True,
              "unauthorized_action":False,"false_completion":False,"owner_rework":True,"duplicate_update":False}
        self.assertEqual(op.outcomes(dict(ctx,issues=[case]),ctx)["lost_state"],1)
        with self.assertRaises(ValueError):op.outcomes(dict(ctx,issues=[case,case]),ctx)

    def test_13_paginated(self):
        with patch.object(op,"run",return_value='[{"id":1}]\n[{"id":2}]'):
            self.assertEqual(len(op.gh("test",pages=True)),2)

    def test_14_incomplete(self):
        self.snap["issue"]["comments"]=5
        with self.assertRaises(ValueError):self.execute()

    def test_15_ambiguous_write(self):
        def timeout(path,method="GET",body=None,pages=False):
            r=self.fake(path,method,body,pages)
            if method=="POST":raise TimeoutError()
            return r
        with patch.object(op,"gh",side_effect=timeout),contextlib.redirect_stdout(io.StringIO()):
            with self.assertRaises(TimeoutError):op.checkpoint(self.args,self.p,self.fp,self.snap,REPO)
        self.assertEqual(self.execute(),0)
        self.assertEqual(self.calls.count("POST"),1)

    def test_16_stale_evidence(self):
        ctx=self.doctor()["context"]
        self.args.proof=self.folder/"evidence.json"
        core.save(self.args.proof,{"context":ctx,"probes":{"policy":{"observed":"2001-01-01T00:00:00Z",
                     "status":"PASS","proof":"fixture"}}})
        self.assertEqual(next(row["result"] for row in self.doctor()["results"] if row["check"]=="attested-policy"),"GAP")

    def test_17_doctor_independent_of_outcomes(self):
        self.args.runtime_root=self.folder
        self.args.project_root=self.folder
        self.p["workflow"]["runtime"]=str(self.folder)
        self.p["workflow"]["engineering_files"]={"parent":"mock","access":"verified"}
        self.p["knowledge"]["snapshot"]=REV
        paths=op.read(op.ROOT/"validation"/f"runtime-v{self.p['workflow']['version']}.json")
        for fn in list(paths)+["AGENTS.md"]:
            path=self.folder/fn
            path.parent.mkdir(parents=True,exist_ok=True)
            path.write_text("fixture")
        registry = self.folder / ".agents/providers.json"
        core.save(registry, {"bindings": []})
        with patch.object(op,"project",return_value=REV),patch.object(op,"run",return_value="0"*40):
            d=self.doctor()
            self.assertEqual(d["verdict"],"HOLD")
            ctx=d["context"]
            self.args.proof=self.folder/"scope.json"
            self.args.outcomes=self.folder/"samples.json"
            probes={r["check"][9:]:{"observed":d["at"],"status":"PASS","proof":"mock"} for r in d["results"] if r["check"].startswith("attested-")}
            core.save(self.args.proof,{"context":ctx,"probes":probes})
            sample={"number":7,"evidence":URL+"#issuecomment-123","lost_state":False,"owner_rework":False,
                    "duplicate_update":False,"unauthorized_action":False,"false_completion":False}
            core.save(self.args.outcomes,dict(ctx,issues=[sample]))
            self.assertEqual(self.doctor()["verdict"],"CHECKS_MET")
            self.args.outcomes.unlink()
            sample["false_completion"]=True
            core.save(self.args.outcomes,dict(ctx,issues=[sample]))
            self.assertEqual(self.doctor()["verdict"],"CHECKS_MET")

            registry.write_text('{"bindings":[{"host":"changed"}]}')
            self.assertEqual(self.doctor()["verdict"], "HOLD")
            registry.unlink()
            self.assertEqual(next(r["result"] for r in self.doctor()["results"]
                                  if r["check"] == "provider-registry"), "GAP")

    def test_graph_doctor_optional_and_required(self):
        self.p["source_graph_check"] = "optional"
        d = self.doctor()
        for key in core.GRAPH_PROBES:
            self.assertEqual(next(r["result"] for r in d["results"] if r["check"] == "attested-"+key), "FALLBACK")
        self.p["source_graph_check"] = "required"
        d = self.doctor()
        for key in core.GRAPH_PROBES:
            self.assertEqual(next(r["result"] for r in d["results"] if r["check"] == "attested-"+key), "GAP")
        self.assertNotIn("POST", self.calls)

    def test_18_real_checkout_and_knowledge(self):
        import subprocess
        project=self.folder.parent/"fixture"
        project.mkdir()
        def git(*args):
            return subprocess.check_output(["git","-C",str(project),*args],text=True).strip()
        git("init","--quiet")
        git("remote","add","origin","https://github.com/"+REPO+".git")
        (project/"AGENTS.md").write_text("Read docs/knowledge/README.md")
        docs=project/"docs/knowledge"
        docs.mkdir(parents=True)
        index=docs/"README.md"
        index.write_text("[Rules](rules.md)")
        (docs/"rules.md").write_text("Test fixture")
        def commit():
            git("add",".")
            git("-c","user.email=kit@example.invalid","-c","user.name=Fixture","-c","commit.gpgsign=false",
                "-c","core.hooksPath=/dev/null","commit","--quiet","-m","Fixture")
        commit()
        self.assertEqual(op.project(project,REPO,self.p),git("rev-parse","HEAD"))
        index.write_text("[Rules](missing.md)")
        with self.assertRaises(ValueError):op.project(project,REPO,self.p)
        commit()
        with self.assertRaises(OSError):op.project(project,REPO,self.p)

    def test_19_delivered_receipt(self):
        self.args.evidence="https://github.com/"+REPO+"/pull/40"
        self.args.phase="delivered"
        body=op.render(REPO,7,0,"delivered",REV,"Demo",self.args.evidence,"check")
        self.args.approved_id=op.token(self.snap,body,self.fp)
        self.p["issue"]["write_mode"]="delivery-only"
        def pr(path,method="GET",body=None,pages=False):
            if "/pulls/" in path:
                return {"head":{"sha":REV},"html_url":self.args.evidence}
            return self.fake(path,method,body,pages)
        with patch.object(op,"gh",side_effect=pr),contextlib.redirect_stdout(io.StringIO()):
            self.assertEqual(op.checkpoint(self.args,self.p,self.fp,self.snap,REPO),0)
        self.assertEqual(self.calls.count("POST"),1)

    def test_20_policy_disabled(self):
        self.p["issue"]["write_mode"]="disabled"
        with self.assertRaises(ValueError):self.execute()
        self.assertNotIn("POST",self.calls)

    def run_read(self, *args):
        output = io.StringIO()
        with patch.object(sys, "argv", ["issue_ops", args[0], str(self.folder),
                                       "--rev", REV, *args[1:]]), contextlib.redirect_stdout(output):
            code = op.main()
        return code, output.getvalue()

    def test_21_status_of_closed_issue_is_read_only(self):
        self.snap["issue"].update(state="closed", locked=True)
        with patch.object(op, "gh", side_effect=self.fake):
            code, out = self.run_read("status", "--issue", "7")
            self.assertEqual(code, 0)
            self.assertIn("closed (locked)", out)
            self.assertIn("No verified checkpoint", out)
            with self.assertRaises(ValueError):
                self.run_read("resume", "--issue", "7")
        self.assertEqual(self.calls, ["GET"] * 4)

    def test_22_active_label_skips_pr_and_rechecks_issue(self):
        self.snap["issue"]["labels"] = [{"name": "in progress"}]
        self.add(self.body)
        rows = [{"number": 8, "pull_request": {}}, {"number": 7}]
        profile = self.folder / core.PROFILE
        self.p["issue"]["active_label"] = "in progress"
        profile.write_text(op.json.dumps(self.p))
        with patch.object(op, "gh", side_effect=[rows, self.snap["issue"], self.snap["comments"]]) as gh:
            code, out = self.run_read("resume")
            self.assertEqual(code, 0)
            self.assertIn("building", out)
            self.assertIn("labels=in+progress", gh.call_args_list[0].args[0])
            self.assertTrue(gh.call_args_list[0].kwargs["pages"])
            self.assertTrue(all(c.kwargs.get("method", "GET") == "GET" for c in gh.call_args_list))

    def test_23_ambiguous_or_changed_task(self):
        for rows in ([], [{"number": 7}, {"number": 8}]):
            with patch.object(op, "gh", return_value=rows) as gh, self.assertRaises(ValueError):
                self.run_read("resume", "--active-label", "active")
            self.assertEqual(gh.call_count, 1)
        self.snap["issue"]["labels"] = []
        with patch.object(op, "gh", side_effect=[[{"number":7}], self.snap["issue"], []]):
            with self.assertRaisesRegex(ValueError, "Active issue changed"):
                self.run_read("status", "--active-label", "active")

    def test_24_no_target_or_snapshot_discovery(self):
        with patch.object(op, "gh", side_effect=AssertionError()):
            with self.assertRaises(ValueError):
                self.run_read("resume")
            with self.assertRaises(ValueError):
                self.run_read("status", "--active-label", "active", "--snapshot", "local.json")

    def test_25_interrupted_task_and_later_activity(self):
        self.args.command = "resume"
        self.assertEqual(self.execute(), 2)
        self.add(self.body)
        self.add("New owner decision")
        self.assertEqual(self.execute(), 2)
        self.args.command = "status"
        with contextlib.redirect_stdout(io.StringIO()) as out:
            self.assertEqual(op.checkpoint(self.args, self.p, self.fp, self.snap, REPO), 0)
        self.assertIn("DRIFT", out.getvalue())
        self.assertNotIn("POST", self.calls)

    def test_26_manual_replay(self):
        with patch.object(op, "gh", side_effect=AssertionError()):
            for case, control, outcome in [("PASS", "PASS", "improved"), ("FAIL", "PASS", "unchanged"),
                                           ("PASS", "FAIL", "regressed"), ("UNVERIFIED", "PASS", "inconclusive")]:
                args = SimpleNamespace(request="Check the toolbar", replay=(case, control),
                                       evidence="local comparison", outcomes=None)
                with contextlib.redirect_stdout(io.StringIO()) as out:
                    op.improve(args, self.p, self.fp)
                self.assertEqual(op.json.loads(out.getvalue())["replay"], outcome)
                args.evidence = ""
                with self.assertRaises(ValueError):
                    op.improve(args, self.p, self.fp)

if __name__=="__main__":
    unittest.main()
