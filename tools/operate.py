"""Local, offline checks. No network, code execution from profiles or approval grants."""
import argparse
import datetime as dt
import hashlib
import json
import os
from pathlib import Path
import sys
import autonomy
import acceptance
import integrations as links

ROOT = Path(__file__).resolve().parents[1]
PROFILE = "project-profile.yaml"
POLICY = "approval-policy.yaml"
WORKFLOW_PINS = {
    "2.19": "a6b9a08759f0c078ab80db1104859438e8c3d24b",
    "2.20": "1e0ba3dbc419d7eb490aa2eea35517960b7de436",
    "2.21": "a86415e7f7cbd7616db2f358f170596da78889c5",
    "2.22": "cc8b3020995be607659d4f9d28715854e60bde11",
    "2.23": "73d1b1e7efa453086aeffb0166c46315ee44ddd8",
    "2.24": "59e53adbda009a52bbadb6afe9e24fe86e22ba7a",
}
GROUPS = {
    "plan": ["scope", "instructions", "knowledge", "workflow", "requirements", "host_execution"],
    "build": ["workspace", "records", "checks", "plan_approval"],
    "review": ["tests", "independent_review"],
    "deliver": ["diff", "delivery_approval", "delivery_access"],
    "finish": ["delivery_receipt"],
    "resume": ["recovery"],
    "unattended": ["recovery", "persistence", "pilot", "schedule_approval", "stop_conditions", "resource_budget"]
}
STATES = {"UNVERIFIED", "PENDING", "BLOCKED", "FAIL", "PASS", "NA"}
def require(test, msg):
    if not test:
        raise ValueError(msg)

def distinct(pairs):
    result = {}
    for key, val in pairs:
        require(key not in result, "Duplicate key: " + key)
        result[key] = val
    return result

def read(path):
    data = json.loads(path.read_text(encoding="utf-8"), object_pairs_hook=distinct)
    require(isinstance(data, dict), "Expected object in " + str(path))
    return data

def save(path, data):
    # Always create a fresh file. No overwrite, including symlinks.
    with os.fdopen(os.open(str(path), os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600),
                   "w", encoding="utf-8") as handle:
        json.dump(data, handle, indent=2, ensure_ascii=False)
        handle.write("\n")

def text(value):
    return isinstance(value, str) and value.strip().lower() not in {
        "", "pending", "unknown", "todo", "none", "unverified", "tbd", "n/a", "..."}

def digest(data):
    return hashlib.sha256(data).hexdigest()

def config(folder):
    p, policy = read(folder / PROFILE), read(folder / POLICY)
    return validate(p, policy)

RESOURCE_FIELDS = ("max_minutes", "max_tokens", "max_image_inputs", "max_retries")


def resource_limits(profile):
    limits = profile.get("resource_limits", {})
    require(isinstance(limits, dict) and set(limits) <= set(RESOURCE_FIELDS),
            "Unknown or invalid resource_limits setting")
    for key, value in limits.items():
        require(value is None or (type(value) is int and value > 0),
                "Use a positive integer or null for resource_limits." + key)
    return {key: limits.get(key) for key in RESOURCE_FIELDS}


GRAPH_PROBES = ("graph-availability", "graph-freshness", "graph-persistence")


def source_graph_check(profile):
    mode = profile.get("source_graph_check", "unconfigured")
    require(isinstance(mode, str) and mode in ("unconfigured", "optional", "required"),
            "Invalid source_graph_check: use unconfigured, optional or required")
    return mode


AUTO_PROBES = ("automation-policy", "single-writer", "event-deduplication", "stop-controls",
               "pilot", "resource-budget", "recovery-drill", "persistence")


def automation(folder):
    return read(folder / POLICY).get("automation", autonomy.DISABLED)


def automation_gaps(p, rules):
    if rules == autonomy.DISABLED:
        return []
    gaps = []
    try:
        autonomy.policy(rules)
    except (TypeError, ValueError, KeyError, AttributeError):
        gaps.append("automation-policy")
    if p["autonomy_target"] not in ("L3", "L4"):
        gaps.append("autonomy-target")
    if not all(text(p[k]) for k in ("project", "host", "repository", "branch")) or not all(
            text(p["knowledge"][k]) for k in ("entry", "index")) or not text(links.routes(p)["source_control"]["provider"]):
        gaps.append("project-context")
    tracker = links.tracker(p)
    mapping = links.status_mapping(p)
    if not mapping or not text(tracker["target"]) or mapping.get("actor", rules.get("actor")) != rules.get("actor"):
        gaps.append("task-status")
    if tracker["provider"] == links.NATIVE and (p["issue"]["write_mode"] != "approved-milestones"
            or not text(p["issue"]["milestone_policy"]) or rules.get("actor") not in p["issue"]["trusted_authors"]):
        gaps.append("milestone-access")
    w = p["workflow"]
    if not all(text(w[k]) for k in ("name", "pin", "runtime", "rules")):
        gaps.append("workflow-execution")
    if w["name"] == "AI SDLC Workflow" and (w["version"] != "2.24" or w["pin"] != WORKFLOW_PINS.get("2.24")):
        gaps.append("workflow-pin")
    if w["engineering_files"]["access"] != "verified" or not text(w["engineering_files"]["parent"]):
        gaps.append("engineering-files")
    if type(rules.get("max_retries")) is int and resource_limits(p)["max_retries"] is not None and rules["max_retries"] > resource_limits(p)["max_retries"]:
        gaps.append("retry-policy")
    return gaps


def validate(p, policy):
    require(p.get("schema") == 1 and policy.get("schema") == 1, "Unsupported schema")
    require(p.get("policy") == POLICY, "Use a sibling approval-policy.yaml")
    for name, data in [(PROFILE, p), (POLICY, policy)]:
        model = read(ROOT / "templates" / name)
        for key, val in model.items():
            if key in ("automation", "integrations", "resource_limits", "source_graph_check"):
                continue  # validated separately, including legacy profiles
            require(type(data.get(key)) is type(val), "Missing or invalid " + key)
            if isinstance(val, dict):
                for k, v in val.items():
                    require(type(data[key].get(k)) is type(v), "Missing or invalid " + key + "." + k)
    require(p["autonomy_target"] in {"L0","L1","L2","L3","L4"}, "Unknown autonomy target")
    require(all(policy[k] is False for k in ["merge", "force_push", "protected_branch_push", "production"]),
            "This release excludes merge, production and protected or forced pushes")
    require(policy["independent_review"], "Independent review required for this kit")
    require(p["bot"] == read(ROOT / "templates" / PROFILE)["bot"] and p["bot"]["improvement"]=="user-request-only",
            "Use the session-only bot profile with improvement on explicit request")
    rules = policy.get("automation", autonomy.DISABLED)
    require(isinstance(rules, dict), "Expected automation object")
    if rules != autonomy.DISABLED:
        require(rules.get("mode") == "autonomous", "Invalid automation mode")
    resource_limits(p)
    source_graph_check(p)
    links.validate(p)
    links.status_mapping(p)
    if links.tracker(p)["provider"] == links.NATIVE:
        require(all(text(a) for a in p["issue"]["trusted_authors"]), "Invalid author")
    f=p["workflow"]["engineering_files"]
    require(isinstance(f.get("parent"),str) and isinstance(f.get("access"),str),"Invalid engineering file settings")
    return p, digest(json.dumps([p, policy], sort_keys=True).encode())

def init(args):
    src = ROOT / ("examples/demo" if args.template == "demo" else "templates")
    a = read(src / PROFILE)
    b = read(ROOT / "templates" / POLICY)
    args.folder.mkdir(mode=0o700, parents=False, exist_ok=False)
    save(args.folder / PROFILE, a)
    save(args.folder / POLICY, b)
    print("Created private draft in", args.folder, "No capabilities verified.")

def context(args):
    p, fingerprint = config(args.folder)
    require(all(text(v) for v in [args.task, args.rev, p["project"],p["host"],p["repository"]]),
            "Supply real project, repository, host, task and revision")
    return p, {"task":args.task, "revision":args.rev, "project":p["project"],
               "host":p["host"], "configuration":fingerprint}

UI_SUFFIXES = {".css", ".scss", ".sass", ".less", ".html", ".htm", ".jsx", ".tsx",
               ".vue", ".svelte", ".astro", ".svg", ".xaml", ".swiftui", ".hbs"}
UI_FOLDERS = {"components", "pages", "screens", "styles", "views", "ui"}


def suggests_ui(name):
    path = Path(name.replace("\\", "/").lower())
    return path.suffix in UI_SUFFIXES or bool(UI_FOLDERS.intersection(path.parts[:-1]))


def required(stage, ui, design, tracker, notify):
    order = ["plan", "build", "review", "deliver", "finish"]
    stages = order[:order.index(stage)+1] if stage in order else ["plan", stage]
    keys = [k for g in stages for k in GROUPS[g]]
    if ui or design:
        keys.append("browser")
        if "build" in stages:
            keys.append("visual_baseline")
        if "review" in stages:
            keys.extend(["function", "visual_fit", "consistency", "visual_review",
                         "affected_screens", "responsive"])
            if design:
                keys.append("design_fidelity")
        if stage in ("resume", "unattended"):
            keys.append("visual_recovery")
    if design:
        keys.extend(["design_access","design_reference"])
    if tracker:
        keys.append("tracker")
    if notify:
        keys.append("notification")
    return keys

def check(args):
    p, ctx = context(args)
    paths = sorted(set(args.changed))
    if paths:
        ctx["changed_paths"] = digest(json.dumps(paths).encode())
    inferred = any(suggests_ui(path) for path in paths)
    if inferred and not (args.ui or args.design):
        print("UI checks included from supplied paths. Confirm affected screens and references.")
    routes = links.routes(p)
    mode = routes[links.TASK]["provider"]
    keys = required(args.stage, args.ui or inferred, args.design, mode != links.CHAT or args.tracker, args.notify)
    if any(v is not None for v in resource_limits(p).values()) and "resource_budget" not in keys:
        keys.append("resource_budget")
    if source_graph_check(p) == "required":
        keys.extend(k.replace("-", "_") for k in GRAPH_PROBES)
    if "integrations" in p:
        keys.extend(k for k in ("source_control", "browser", "design", "files", "communication")
                    if routes[k]["requirement"] == "required" and k not in keys)
    if mode not in (links.CHAT, links.LOCAL):
        if args.stage in ("build", "review", "deliver", "finish"):
            keys.append("status_started")
        if args.stage == "finish":
            keys.append("status_completed")
    rules = automation(args.folder)
    if rules != autonomy.DISABLED:
        keys.extend(k for k in AUTO_PROBES if k not in keys)
    if args.files and "files" not in keys:
        keys.append("files")
    if args.stage in ("resume","unattended"):
        keys.append("issue_checkpoint" if mode == links.NATIVE else "task_checkpoint")
    if args.brief:
        body = sys.stdin.read() if str(args.brief) == "-" else args.brief.read_text(encoding="utf-8")
        ids = acceptance.from_brief(body)
        ctx["approved_brief"] = digest(body.encode())
        if args.stage in ("review", "deliver", "finish"):
            keys.extend(ids)
    ctx.update(stage=args.stage, required=keys)
    if args.command == "audit":
        report = {"context":ctx, "checks":{k:{"status":"UNVERIFIED","evidence":"","next":""} for k in keys}}
        save(args.file, report)
        print("Blank evidence sheet created. No probes or approvals performed.")
        return 0
    report = read(args.file)
    require(report.get("context") == ctx, "Context changed. Reconcile evidence and create a fresh sheet.")
    rows = report.get("checks")
    require(isinstance(rows, dict) and set(rows) == set(keys), "Missing or unexpected check keys")
    gaps = automation_gaps(p, rules)
    def need(name, value):
        if not text(value):
            gaps.append("profile." + name)
    need("branch", p["branch"])
    for k in ["entry","index"]:
        need("knowledge."+k, p["knowledge"][k])
    builtin = p["workflow"]["name"] == "Agent Handoff"
    for k in (["name"] if builtin else ["name","source","pin","version","setup","validation","runtime","rules"]):
        need("workflow."+k, p["workflow"][k])
    workflow = p["workflow"]
    if workflow["name"] == "AI SDLC Workflow" and workflow["version"] in WORKFLOW_PINS:
        require(workflow["pin"] == WORKFLOW_PINS[workflow["version"]], "Unexpected AI SDLC Workflow pin")
    if not builtin and ("records" in keys or "recovery" in keys):
        need("workflow.engineering_files.parent",p["workflow"]["engineering_files"]["parent"])
        if p["workflow"]["engineering_files"]["access"] != "verified":
            gaps.append("workflow.engineering_files.access")
    aliases = {"notification": "communication", "design_access": "design", "tracker": links.TASK}
    for key in keys:
        capability = aliases.get(key, key)
        if capability in routes:
            need(capability, routes[capability]["provider"])
    if mode == links.NATIVE:
        need("task target", routes[links.TASK]["target"])
    if mode == links.CHAT and ("tracker" in keys or "recovery" in keys):
        gaps.append("conversation only, no durable recovery")
    if "browser" in keys and (not p["ui"]["viewports"] or not all(text(v) for v in p["ui"]["viewports"])):
        gaps.append("ui.viewports")
    if args.stage in {"build","review","deliver","finish"} and p["autonomy_target"] == "L0":
        gaps.append("advisory mode")
    if args.stage == "unattended":
        if not read(args.folder / POLICY)["scheduled_runs"] or p["autonomy_target"] not in {"L3","L4"}:
            gaps.append("unattended mode disabled")
    for key in keys:
        row = rows[key]
        require(isinstance(row,dict) and isinstance(row.get("status"),str) and row["status"] in STATES,
                "Invalid status for " + key)
        if row["status"] != "PASS" or not text(row.get("evidence")):
            gaps.append(key + " (" + row["status"] + ")")
    print("Evidence sheet incomplete: " + ", ".join(gaps) if gaps else
          "All required entries supplied. Inspect actual evidence and permissions before acting.")
    print("Self-reported evidence only. This check cannot grant permission or verify external services.")
    return 2 if gaps else 0

def locator(args):
    _, ctx = context(args)
    # Only hash explicitly named local files. Never follow a path supplied by a handoff.
    items = {}
    for path in args.records:
        require(path.is_file() and not path.is_symlink(), "Expected a regular record file")
        require(path.name not in items, "Duplicate filename in record list")
        items[path.name] = digest(path.read_bytes())
    link = {"context":ctx, "record_digests":items}
    if args.command == "fingerprint":
        save(args.file, link)
        print("Wrote a comparison snapshot only. Preserve the original records.")
    else:
        if read(args.file) != link:
            print("DRIFT: reconcile the live task, revision, configuration and record files. Do not auto-resume.")
            return 2
        print("Snapshot matches. Inspect current approvals, dirty files and remote activity before resuming.")
    return 0

def inspect_files(args):
    p, _ = config(args.folder)
    targets = [("project", args.project_root, p["knowledge"][k]) for k in ("entry","index")]
    if args.runtime_root:
        workflow = p["workflow"]
        require(workflow["name"] == "AI SDLC Workflow" and workflow["version"] in WORKFLOW_PINS,
                "Unsupported AI SDLC Workflow version")
        require(workflow["pin"] == WORKFLOW_PINS[workflow["version"]], "Unexpected AI SDLC Workflow pin")
        paths = ["AGENTS.md", ".agents/workflow/execution.md", ".agents/workflow/governance.md",
                 ".agents/workflow/project-knowledge.md", ".agents/skills/" + args.skill + "/SKILL.md"]
        if workflow["version"] == "2.24":
            paths.extend([".agents/workflow/autonomy.py", ".agents/workflow/execution-monitoring.md"])
            if args.skill == "implement-feature":
                paths.append(".agents/skills/implement-feature/references/state.py")
        if workflow["version"] in ("2.23", "2.24"):
            paths.append(".agents/workflow/development-tools.md")
        if args.skill == "implement-feature":
            paths.append(".agents/skills/implement-feature/references/task-record.md")
            paths.extend(f for f in read(ROOT/"validation"/f"runtime-v{workflow['version']}.json")
                         if "/task-templates/" in f)
        if args.ui or args.skill == "enhance-ui":
            paths.append(".agents/skills/enhance-ui/references/visual-assurance.md")
        targets.extend(("runtime", args.runtime_root, rel) for rel in paths)
    failed = False
    for label, folder, rel in targets:
        root = folder.resolve(strict=True)
        require(root.is_dir(), "Supply an authorized directory")
        require(text(rel) and not Path(rel).is_absolute() and ".." not in Path(rel).parts,
                "Expected a relative file path under the approved root")
        path = (root/rel).resolve()
        require(root in path.parents, "File points outside the approved root")
        ok = path.is_file() and path.stat().st_size > 0
        if ok:
            with path.open("rb") as f:
                ok = bool(f.read(1))
        print(label, rel, "PRESENT" if ok else "MISSING OR EMPTY")
        failed |= not ok
    print("Presence only. Verify revision, source, rules, execution and approval separately.")
    return 2 if failed else 0

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="command",required=True)
    cmd = sub.add_parser("init")
    cmd.add_argument("folder",type=Path)
    cmd.add_argument("--template",choices=["generic","demo"],default="generic")
    cmd = sub.add_parser("inspect")
    cmd.add_argument("folder",type=Path)
    cmd.add_argument("--project-root",type=Path,required=True)
    cmd.add_argument("--runtime-root",type=Path)
    cmd.add_argument("--skill",default="implement-feature",
                     choices=["implement-feature","fix-bug","enhance-ui","refactor-code","documentation","explain-code"])
    cmd.add_argument("--ui",action="store_true")
    for name in ["audit","check","fingerprint","compare"]:
        cmd = sub.add_parser(name)
        cmd.add_argument("folder",type=Path)
        cmd.add_argument("file",type=Path)
        cmd.add_argument("--task",required=True)
        cmd.add_argument("--rev",required=True)
        if name in ["audit","check"]:
            cmd.add_argument("--stage",choices=list(GROUPS),required=True)
            cmd.add_argument("--brief", type=Path, help="Approved Markdown brief, or - for stdin")
            cmd.add_argument("--changed", nargs="+", default=[], metavar="PATH",
                             help="Include UI checks for likely visual files in the supplied diff")
            for flag in ["ui","design","tracker","notify","files"]:
                cmd.add_argument("--"+flag, action="store_true")
        else:
            cmd.add_argument("--records",nargs="+",type=Path,required=True)
    args = parser.parse_args()
    if args.command == "inspect":
        return inspect_files(args)
    if args.command == "init":
        return init(args) or 0
    return check(args) if args.command in ["audit","check"] else locator(args)

if __name__ == "__main__":
    try:
        sys.exit(main())
    except (ValueError, OSError, KeyError, TypeError, AttributeError) as error:
        print("Check failed:", error, file=sys.stderr)
        sys.exit(1)
