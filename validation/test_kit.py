"""Run with python3 -B validation/test_kit.py -v from an extracted release."""
import json
import re
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
CLI = ROOT/"tools/operate.py"

def write(path, data):
    path.write_text(json.dumps(data), encoding="utf-8")

def read(path):
    return json.loads(path.read_text(encoding="utf-8"))

class Tests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.d = Path(tmp.name)
        self.home = self.d/"owner"
        self.call(0, "init", self.home, "--template", "demo")
        self.profile = self.home/"project-profile.yaml"
        self.policy = self.home/"approval-policy.yaml"
        self.sheet = self.d/"checks.json"
        self.common = [self.home,self.sheet,"--task","T-1","--rev","r1"]
        self.record = self.d/"plan.md"
        self.record.write_text("first", encoding="utf-8")
        self.snap = self.common+["--records",self.record]

    def call(self, expected, *params):
        r = subprocess.run([sys.executable,"-B",str(CLI),*map(str,params)],cwd=self.d,
                           text=True,capture_output=True)
        self.assertEqual(r.returncode,expected, r.stdout+r.stderr)
        self.assertNotIn("Traceback", r.stderr)
        return r.stdout+r.stderr

    def fill(self,stage="review",*flags):
        p=read(self.profile)
        p["workflow"]["runtime"]="synthetic root"
        p["workflow"]["engineering_files"]={"parent":"synthetic records","access":"verified"}
        write(self.profile,p)
        args=self.common+["--stage",stage,*flags]
        self.call(0,"audit",*args)
        evidence=read(self.sheet)
        for row in evidence["checks"].values():
            row.update(status="PASS",evidence="synthetic test only")
        write(self.sheet,evidence)
        return args

    def test_01_links(self):
        # Check local paths and GitHub fragments, excluding copyable code samples.
        docs = {}
        for source in ROOT.rglob("*.md"):
            body = source.read_text(encoding="utf-8")
            docs[source] = re.sub(r"^```[^\n]*\n.*?^```[ \t]*$", "", body, flags=re.M | re.S)
        anchors = {}
        for source, body in docs.items():
            headings = re.findall(r"^#{1,6} +(.+)$", body, re.M)
            anchors[source] = {
                re.sub(r"[^\w -]", "", heading.lower()).replace(" ", "-")
                for heading in headings
            }
        for source, body in docs.items():
            for link in re.findall(r"\]\(([^)]+)\)", body):
                if link.startswith("https://"):
                    continue
                path, _, fragment = link.partition("#")
                target = (source.parent / path).resolve() if path else source
                with self.subTest(source=source.relative_to(ROOT), link=link):
                    self.assertIn(ROOT, target.parents)
                    self.assertTrue(target.is_file())
                    if fragment:
                        self.assertIn(fragment, anchors.get(target, set()))

    def test_02_generic_init(self):
        self.call(0,"init",self.d/"generic")
        self.assertFalse(read(self.d/"generic/project-profile.yaml")["project"])
        self.assertFalse(read(self.policy)["scheduled_runs"])

    def test_03_no_overwrite(self):
        old=self.profile.read_bytes()
        self.call(1,"init",self.home)
        self.assertEqual(old,self.profile.read_bytes())

    def test_04_unverified_example(self):
        args=self.common+["--stage","plan","--design","--tracker"]
        self.call(0,"audit",*args)
        self.assertIn("workflow.runtime",self.call(2,"check",*args))
        self.call(1,"audit",*args)

    def test_05_valid_synthetic_sheet(self):
        self.assertIn("cannot grant",self.call(0,"check",*self.fill("deliver","--design","--tracker")))

    def test_06_empty_evidence(self):
        args=self.fill()
        x=read(self.sheet)
        x["checks"]["tests"]["evidence"]=" "
        write(self.sheet,x)
        self.call(2,"check",*args)

    def test_07_visual_fail(self):
        args=self.fill("review","--ui")
        x=read(self.sheet)
        x["checks"]["visual_fit"]["status"]="FAIL"
        write(self.sheet,x)
        self.assertIn("visual_fit",self.call(2,"check",*args))

    def test_08_independent_review_cannot_be_skipped(self):
        args=self.fill()
        x=read(self.sheet)
        x["checks"]["independent_review"]["status"]="NA"
        write(self.sheet,x)
        self.call(2,"check",*args)

    def test_09_missing_row(self):
        args=self.fill()
        x=read(self.sheet)
        del x["checks"]["plan_approval"]
        write(self.sheet,x)
        self.call(1,"check",*args)

    def test_10_wrong_revision(self):
        args=self.fill()
        args[5]="r2"
        self.call(1,"check",*args)

    def test_11_cross_project(self):
        args=self.fill()
        x=read(self.profile)
        x["project"]="Another"
        write(self.profile,x)
        self.call(1,"check",*args)

    def test_12_policy_change(self):
        args=self.fill()
        x=read(self.policy)
        x["tracker"]="different rule"
        write(self.policy,x)
        self.call(1,"check",*args)

    def test_13_unattended_default(self):
        args=self.fill("unattended")
        self.assertIn("disabled",self.call(2,"check",*args))

    def test_14_scope_flags(self):
        args=self.fill("plan","--design")
        self.call(1,"check",*args[:-1])

    def test_15_checkpoint_and_resume(self):
        self.call(0,"fingerprint",*self.snap)
        self.call(0,"compare",*self.snap)
        self.call(1,"fingerprint",*self.snap)

    def test_16_detect_changed_record(self):
        self.call(0,"fingerprint",*self.snap)
        self.record.write_text("second",encoding="utf-8")
        self.assertIn("DRIFT",self.call(2,"compare",*self.snap))

    def test_17_record_deleted(self):
        self.call(0,"fingerprint",*self.snap)
        self.record.unlink()
        self.call(1,"compare",*self.snap)

    def test_18_wrong_task(self):
        self.call(0,"fingerprint",*self.snap)
        self.snap[3]="T-2"
        self.call(2,"compare",*self.snap)

    def test_19_duplicate_fields(self):
        self.profile.write_text('{"host":"foo","host":"bar"}',encoding="utf-8")
        self.assertIn("Duplicate key",self.call(1,"fingerprint",*self.snap))

    def test_20_read_only_layout(self):
        args=["inspect",self.home,"--project-root",self.d]
        self.call(2,*args)
        for name in ["AGENTS.md","docs/knowledge/README.md"]:
            path=self.d/name
            path.parent.mkdir(parents=True,exist_ok=True)
            path.write_text("fixture", encoding="utf-8")
        self.call(0,*args)
        self.call(2,*args,"--runtime-root",self.d,"--ui")

    def test_21_path_escape(self):
        p=read(self.profile)
        p["knowledge"]["index"]="../outside.md"
        write(self.profile,p)
        self.call(1,"inspect",self.home,"--project-root",self.d)

    def test_22_wrong_pin(self):
        p=read(self.profile)
        p["workflow"]["pin"]="main"
        write(self.profile,p)
        self.assertIn("pin",self.call(1,"inspect",self.home,"--project-root",self.d,"--runtime-root",self.d))

    def test_23_policy_not_relaxed(self):
        p=read(self.policy)
        p["merge"]=True
        write(self.policy,p)
        self.call(1,"fingerprint",*self.snap)

    def test_24_extra_recipient(self):
        p=read(self.profile)
        p["services"]["notifications"]="conversation only"
        write(self.profile,p)
        args=self.fill("plan","--notify")
        self.call(2,"check",*args)

    def test_25_changed_paths_activate_ui_and_bind_scope(self):
        args = self.fill("review", "--changed", "lib/rules.py", "app/Header.TSX")
        checks = read(self.sheet)["checks"]
        for key in ("browser", "visual_fit", "consistency", "affected_screens", "responsive", "visual_review"):
            self.assertIn(key, checks)
        self.call(0, "check", *args)
        self.call(1, "check", *args[:-1], "app/Other.tsx")

    def test_26_visual_resume_reconciles_pending_work(self):
        args = self.fill("resume", "--changed", r"src\views\toolbar.js")
        sheet = read(self.sheet)
        self.assertNotIn("visual_review", sheet["checks"])
        sheet["checks"]["visual_recovery"]["status"] = "UNVERIFIED"
        write(self.sheet, sheet)
        self.assertIn("visual_recovery", self.call(2, "check", *args))

    def test_27_design_mismatch_blocks_delivery(self):
        args = self.fill("deliver", "--design")
        sheet = read(self.sheet)
        sheet["checks"]["design_fidelity"]["status"] = "FAIL"
        write(self.sheet, sheet)
        self.assertIn("design_fidelity", self.call(2, "check", *args))

    def test_28_no_visible_change(self):
        args = self.fill("review", "--changed", "api/model.py")
        self.assertNotIn("visual_review", read(self.sheet)["checks"])
        self.call(0, "check", *args)

    def test_29_workflow_pins_and_template_presence(self):
        profile = read(self.profile)
        demo = profile["workflow"].copy()
        self.assertEqual(demo["version"], "2.24")
        for version, pin in (("2.19", "a6b9a08759f0c078ab80db1104859438e8c3d24b"), ("2.20", "1e0ba3dbc419d7eb490aa2eea35517960b7de436"), ("2.21", "a86415e7f7cbd7616db2f358f170596da78889c5"), ("2.22", "cc8b3020995be607659d4f9d28715854e60bde11"), ("2.23", "73d1b1e7efa453086aeffb0166c46315ee44ddd8"), ("2.24", demo["pin"])):
            profile["workflow"].update(version=version, pin=pin)
            write(self.profile, profile)
            paths = read(ROOT / "validation" / ("runtime-v" + version + ".json"))
            for name in ["AGENTS.md", "docs/knowledge/README.md", *paths]:
                path = self.d / name
                path.parent.mkdir(parents=True, exist_ok=True)
                path.write_text("fixture", encoding="utf-8")
            args = ["inspect", self.home, "--project-root", self.d, "--runtime-root", self.d]
            self.call(0, *args)
        (self.d / ".agents/skills/implement-feature/references/task-templates/spec.md").unlink()
        self.assertIn("spec.md", self.call(2, *args))

    def test_host_execution_gap_blocks_readiness(self):
        args = self.fill("review", "--ui")
        evidence = read(self.sheet)
        evidence["checks"]["host_execution"].update(status="BLOCKED", evidence="missing host capability")
        write(self.sheet, evidence)
        self.assertIn("host_execution (BLOCKED)", self.call(2, "check", *args))

    def test_configured_budget_supervised_requires_evidence(self):
        p = read(self.profile)
        p["resource_limits"] = {"max_tokens": 100}
        write(self.profile, p)
        args = self.fill("review")
        evidence = read(self.sheet)
        self.assertIn("resource_budget", evidence["checks"])
        evidence["checks"]["resource_budget"].update(status="BLOCKED", evidence="unobservable limit")
        write(self.sheet, evidence)
        self.assertIn("resource_budget (BLOCKED)", self.call(2, "check", *args))

    def test_graph_required_evidence_blocks_readiness(self):
        p = read(self.profile)
        p["source_graph_check"] = "required"
        write(self.profile, p)
        args = self.fill("review")
        evidence = read(self.sheet)
        for key in ("graph_availability", "graph_freshness", "graph_persistence"):
            self.assertIn(key, evidence["checks"])
        evidence["checks"]["graph_freshness"].update(status="BLOCKED", evidence="stale graph")
        write(self.sheet, evidence)
        self.assertIn("graph_freshness (BLOCKED)", self.call(2, "check", *args))

    def test_graph_optional_evidence_does_not_add_gate(self):
        p = read(self.profile)
        p["source_graph_check"] = "optional"
        write(self.profile, p)
        args = self.fill("review")
        evidence = read(self.sheet)
        self.assertFalse(any(k.startswith("graph_") for k in evidence["checks"]))
        self.call(0, "check", *args)

    def test_30_evidence_by_ac(self):
        sample = (ROOT / "templates/README.md").read_text(encoding="utf-8").split("## Example issue\n")[1]
        brief_path = self.d / "approved.md"
        body = sample.split("```markdown\n")[1].split("\n```")[0]
        brief_path.write_text(body, encoding="utf-8")
        args = self.fill("finish", "--brief", brief_path, "--ui")
        sheet = read(self.sheet)
        self.assertIn("visual_fit", sheet["checks"])
        self.assertIn("status_completed", sheet["checks"])
        self.assertEqual([k for k in sheet["checks"] if k.startswith("AC-")], ["AC-01", "AC-02", "AC-03"])
        self.call(0, "check", *args)
        sheet["checks"]["AC-03"]["status"] = "UNVERIFIED"
        write(self.sheet, sheet)
        self.assertIn("AC-03", self.call(2, "check", *args))
        del sheet["checks"]["AC-03"]
        write(self.sheet, sheet)
        self.call(1, "check", *args)
        brief_path.write_text(body.replace("390px", "375px"), encoding="utf-8")
        self.assertIn("Context changed", self.call(1, "check", *args))

if __name__=="__main__":
    unittest.main()
