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
        self.b=brief.Brief(legacy=True)  # Exercise the original lines protocol.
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

    def example_events(self):
        sample = (ROOT / "tools/USAGE.md").read_text(encoding="utf-8").split("```jsonl\n")[1].split("```")[0]
        return [json.loads(line) for line in sample.splitlines()]

    def test_19_preview_matches_issue_and_template(self):
        b = brief.Brief()
        for event in self.example_events()[:-1]:
            response = b.apply(**event)
            if "private_preview" in response:
                preview = response["private_preview"]
                with self.assertRaises(ValueError):
                    b.prepare("demo/project#new", "")
        templates = (ROOT / "templates/README.md").read_text(encoding="utf-8")
        example = templates.split("## Example issue\n")[1].split("```markdown\n")[1].split("\n```")[0]
        self.assertEqual(preview, example)
        self.assertEqual(response["confirmed_description"], example)
        self.assertEqual(b.prepare("demo/project#new", "")["body"],
                         brief.START + "\n" + example + "\n" + brief.END)
        copy = templates.split("```markdown\n")[1].split("\n```")[0]
        def labels(value):
            return [line.split("|")[1].strip() if line.startswith("| AC-") else line.partition(" — ")[0]
                    for line in value.splitlines()]
        self.assertEqual(labels(copy), labels(example))
        self.assertEqual(brief.acceptance.from_brief(example), ("AC-01", "AC-02", "AC-03"))

    def test_20_bad_fields_leave_gate_unchanged(self):
        self.start()
        values = self.example_events()[2]["fields"]
        self.b.apply("draft", section="intent", fields=values)
        for bad in ({}, dict(values, extra="unknown"), dict(values, problem=""),
                    dict(values, outcome="two\nlines"), dict(values, affected="@owner")):
            with self.assertRaises(ValueError):
                self.b.apply("draft", section="intent", fields=bad)
        self.assertEqual(self.b.pending["revision"], 1)
        self.assertEqual(self.b.approved, {})

    def test_21_structured_spec_change_reopens_plan(self):
        events = self.example_events()
        b = brief.Brief()
        for event in events[:-1]:
            b.apply(**event)
        fields = dict(events[4]["fields"], design="Show an accessible icon.")
        b.apply("draft", section="spec", fields=fields)
        self.assertEqual(list(b.approved), ["intent"])
        self.assertNotIn("plan", b.parts)
        with self.assertRaises(ValueError):
            b.apply(**events[5])
        with self.assertRaises(ValueError):
            b.prepare("demo/project#new", "")

    def test_22_format_switch_requires_new_intent(self):
        self.start()
        self.draft("intent")
        self.confirm("intent")
        with self.assertRaises(ValueError):
            self.b.apply(**self.example_events()[4])
        self.b.apply(**self.example_events()[2])
        self.assertFalse(self.b.approved)

    def test_23_structured_limit(self):
        self.start()
        values = self.example_events()[2]["fields"]
        values.update(problem=" ".join(["a"] * 140))
        with self.assertRaisesRegex(ValueError, "150 words"):
            self.b.apply("draft", section="intent", fields=values)

    def test_24_duplicate_field_rejected(self):
        child = subprocess.run([sys.executable, "-B", str(ROOT / "tools/brief.py")],
                               input='{"action":"idea","text":"one","text":"two"}\n',
                               capture_output=True, text=True)
        self.assertEqual(child.returncode, 1)
        self.assertIn("Duplicate key", child.stdout)

    def feature(self, count):
        events = self.example_events()
        session = brief.Brief()
        for event in events[:count]:
            session.apply(**event)
        return session, events

    def test_25_require_distinct_concrete_criteria(self):
        session, events = self.feature(4)
        spec = events[4]["fields"]
        row = spec["acceptance"][0]
        for bad in [[], None, "It works", [row, row], [row, dict(row, id="AC-02")],
                    [dict(row, id="AC-00")], [dict(row, id="one")], [dict(row, result="TBD")],
                    [dict(row, when="")], [dict(row, when="[action]")], [dict(row, result="@team")],
                    [dict(row, result="a\nb")], [dict(row, extra="extra")], [{"id": "AC-01"}]]:
            with self.subTest(bad=bad), self.assertRaises(ValueError):
                session.apply("draft", section="spec", fields=dict(spec, acceptance=bad))
        self.assertIsNone(session.pending)
        self.assertEqual(list(session.approved), ["intent"])

    def test_26_plan_exact_coverage(self):
        session, events = self.feature(6)
        plan = events[6]["fields"]
        for bad in ["Test all", {}, {"AC-01": "Test"}, dict(plan["proof"], extra="Test"),
                    {**plan["proof"], "AC-02": "None"}]:
            with self.subTest(bad=bad), self.assertRaises(ValueError):
                session.apply("draft", section="plan", fields=dict(plan, proof=bad))
        self.assertEqual(list(session.approved), ["intent", "spec"])
        self.assertNotIn("plan", session.parts)

    def test_27_changed_criterion_reopens_spec_and_plan(self):
        session, events = self.feature(8)
        events[4]["fields"]["acceptance"][0]["result"] = "The picker advances to today."
        session.apply(**events[4])
        self.assertEqual(list(session.approved), ["intent"])
        self.assertNotIn("plan", session.parts)
        with self.assertRaises(ValueError):
            session.apply(**events[5])
        with self.assertRaises(ValueError):
            session.prepare("demo/project#new", "")

    def test_28_one_criterion_and_literal_pipe(self):
        session, events = self.feature(4)
        events[4]["fields"]["acceptance"] = [dict(id="AC-07", when="Enter A | B", result="Both values appear.")]
        events[6]["fields"]["proof"] = {"AC-07": "Render the preview."}
        for event in events[4:8]:
            result = session.apply(**event)
        body = result["confirmed_description"]
        self.assertIn("A &#124; B", body)
        self.assertEqual(brief.acceptance.from_brief(body), ("AC-07",))

    def test_29_source_conflict(self):
        session, _ = self.feature(8)
        for body in ("### Acceptance criteria\nOwner text", "## ACs\nExisting checks"):
            with self.assertRaises(ValueError):
                session.prepare("demo/project#7", body)

    def test_30_legacy_format_requires_explicit_replay(self):
        session, events = self.feature(2)
        with self.assertRaises(ValueError):
            session.apply("draft", section="intent", lines=["An old request"])
        events[4]["fields"]["acceptance"] = "The marker moves."
        events[6]["fields"]["proof"] = "Test midnight."
        old = brief.Brief(legacy=True)
        for event in events[:-1]:
            result = old.apply(**event)
        self.assertIn("**Acceptance** — The marker moves.", result["confirmed_description"])

    def test_31_word_budget_includes_criteria(self):
        session, events = self.feature(4)
        events[4]["fields"]["acceptance"][0]["result"] = " ".join(["x"] * 110)
        with self.assertRaisesRegex(ValueError, "150 words"):
            session.apply(**events[4])
        self.assertEqual(list(session.approved), ["intent"])

    def test_32_reject_partial_or_ambiguous_table(self):
        session, _ = self.feature(8)
        body = session.prepare("demo/project#new", "")["body"]
        for bad in [body.replace("| AC-01 |", "| AC-02 |"), body.replace("| AC-01 |", "AC-01"),
                    body.replace("### Acceptance criteria", ""), body + "\n## Spec"]:
            with self.assertRaises(ValueError):
                brief.acceptance.from_brief(bad)

if __name__=="__main__":
    unittest.main()
