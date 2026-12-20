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
        paths=op.read(op.ROOT/"validation/runtime-v2.19.json")
        for fn in list(paths)+["AGENTS.md"]:
            path=self.folder/fn
            path.parent.mkdir(parents=True,exist_ok=True)
            path.write_text("fixture")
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

if __name__=="__main__":
    unittest.main()
