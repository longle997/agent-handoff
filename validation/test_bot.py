"""Bot flow acceptance checks with local inputs only."""
import contextlib
import io
import json
from pathlib import Path
import subprocess
import sys
import unittest
from types import SimpleNamespace
from unittest.mock import patch

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/"tools"))
import brief
import issue_ops as op

class Tests(unittest.TestCase):
    def setUp(self):
        self.b=brief.Brief()
        self.b.apply("idea",text="Highlight today")
    def start(self):
        self.b.apply("brainstorm",decision="Day picker label")
    def draft(self,k):
        return self.b.apply("draft",section=k,lines=[k+" text"])
    def confirm(self,k):
        r=self.b.pending["revision"]
        return self.b.apply("confirm",section=k,revision=r,developer_reply="message-"+str(r))
    def fill(self):
        self.start()
        for k in brief.ORDER:
            self.draft(k)
            self.confirm(k)
    def test_01_no_skipping_discussion(self):
        with self.assertRaises(ValueError):self.draft("intent")
    def test_02_no_early_spec(self):
        self.start()
        self.draft("intent")
        with self.assertRaises(ValueError):self.draft("spec")
    def test_03_no_early_plan(self):
        self.start()
        self.draft("intent")
        self.confirm("intent")
        self.draft("spec")
        with self.assertRaises(ValueError):self.draft("plan")
    def test_04_preview_excludes_publication(self):
        self.start()
        for k in brief.ORDER[:2]:
            self.draft(k)
            self.confirm(k)
        result=self.draft("plan")
        self.assertIn("private_preview", result)
        self.assertNotIn("confirmed_description",result)
        with self.assertRaises(ValueError):self.b.prepare("demo/project#new","")
    def test_05_no_stale_reply(self):
        self.start()
        self.draft("intent")
        self.draft("intent")
        with self.assertRaises(ValueError):self.b.apply("confirm",section="intent",revision=1,developer_reply="stale")
    def test_06_change_spec(self):
        self.fill()
        self.draft("spec")
        self.assertEqual(list(self.b.approved),["intent"])
        self.assertNotIn("plan",self.b.parts)
    def test_07_change_intent(self):
        self.fill()
        self.draft("intent")
        self.assertFalse(self.b.approved)
    def test_08_change_plan(self):
        self.fill()
        self.draft("plan")
        self.assertEqual(list(self.b.approved),["intent","spec"])
    def test_09_limit(self):
        self.start()
        with self.assertRaises(ValueError):
            self.b.apply("draft",section="intent",lines=["x "*150+"x"])
    def test_10_body(self):
        self.fill()
        result=self.b.prepare("demo/project#new","")
        self.assertFalse(result["published"])
        for key in brief.ORDER:
            self.assertEqual(result["body"].count("## "+key.title()),1)
        self.assertNotIn("message-",result["body"])
        self.assertNotIn("Day picker label",result["body"])
    def test_11_preserve(self):
        self.fill()
        s="Human reference\n\nhttps://example.org/test"
        first=self.b.prepare("demo/project#7",s)["body"]
        self.assertTrue(first.startswith(s))
        self.assertFalse(self.b.prepare("demo/project#7",first)["changed"])
        changed=self.b.apply("draft",section="plan",lines=["Recheck"])
        self.confirm("plan")
        new=self.b.prepare("demo/project#7",first+"\nOwner note")["body"]
        self.assertTrue(new.endswith("\nOwner note"))
        self.assertIn("Recheck",new)
        self.assertNotIn("plan text",new)
    def test_12_conflicts(self):
        self.fill()
        for src in ["## Intent\nExisting","## Spec\nAlready decided",brief.START,brief.END+brief.START]:
            with self.assertRaises(ValueError):self.b.prepare("demo/project#7",src)
    def test_13_small_handoff(self):
        s=op.render("demo/project",2,0,"building","a"*40,"Day label added","","Check mobile")
        lines=s.split("\n",1)[1]
        self.assertEqual(lines,"**Done** — Day label added\n\n**Next** — Check mobile")
        self.assertNotIn("a"*40,lines)
    def test_14_manual_only(self):
        with patch.object(op,"outcomes",side_effect=AssertionError()):
            with self.assertRaises(ValueError):
                op.improve(SimpleNamespace(request=" ",outcomes=None),{},None)
    def test_15_improve_requested(self):
        out=io.StringIO()
        with contextlib.redirect_stdout(out),patch.object(op,"doctor",side_effect=AssertionError()):
            op.improve(SimpleNamespace(request="Review UI corrections",outcomes=None),
                       {"repository":"demo/project","host":"fixture"},"test")
        self.assertEqual(json.loads(out.getvalue())["focus"],"Review UI corrections")
    def test_16_doctor_rejects_outcomes(self):
        child=subprocess.run([sys.executable,"-B",str(ROOT/"tools/issue_ops.py"),"doctor",".",
                              "--issue","1","--rev","a"*40,"--outcomes","none"],text=True,capture_output=True)
        self.assertEqual(child.returncode,2)
        self.assertIn("unrecognized arguments",child.stderr)
    def test_17_example(self):
        data=(ROOT/"tools/USAGE.md").read_text(encoding="utf-8").split("\x60\x60\x60jsonl\n")[1].split("\x60\x60\x60")[0]
        child=subprocess.run([sys.executable,"-B",str(ROOT/"tools/brief.py")],text=True,input=data,capture_output=True)
        self.assertEqual(child.returncode,0,child.stdout+child.stderr)
        self.assertFalse(json.loads(child.stdout.splitlines()[-1])["published"])

    def test_18_reused_confirmation(self):
        self.fill()
        result=self.draft("plan")
        with self.assertRaises(ValueError):
            self.b.apply("confirm",section="plan",revision=result["pending"]["revision"],developer_reply="message-3")

if __name__=="__main__":
    unittest.main()
