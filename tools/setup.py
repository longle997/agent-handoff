"""Offline discovery, reviewed private settings and scoped readiness for Agent Handoff."""
import argparse
import copy
import datetime as dt
import json
import os
from pathlib import Path
import re
import shutil
import subprocess
import sys
import tempfile
from urllib.parse import urlsplit

import integrations as links
import providers
from operate import (automation, automation_gaps, AUTO_PROBES, ROOT, PROFILE, POLICY, config, digest, read, require, save, text,
                     validate, WORKFLOW_PINS, suggests_ui, resource_limits, source_graph_check, GRAPH_PROBES)


def identity(data):
    return digest(json.dumps(data, sort_keys=True).encode())


def local_file(root, rel):
    path = root / rel
    return (text(rel) and not Path(rel).is_absolute() and ".." not in Path(rel).parts
            and path.resolve() == path and path.is_file() and path.stat().st_size > 0)


def discover(root):
    require(root.is_dir(), "Select an existing authorized project root")
    paths = ["AGENTS.md", "CLAUDE.md", "PROJECT-KNOWLEDGE.md", "docs/knowledge/README.md",
             "docs/project-knowledge/README.md", ".agents/workflow/governance.md", ".agents/providers.json"]
    result = {"root": str(root), "found": [f for f in paths if local_file(root, f)],
              "commands": [cmd for cmd in ("git", "gh", "glab") if shutil.which(cmd)]}
    if "git" not in result["commands"] or not (root / ".git").exists():
        return result

    def git(*cmd):
        proc = subprocess.run(["git", "--no-optional-locks", "-C", str(root), *cmd],
                              capture_output=True, timeout=10, text=True)
        return proc.stdout.strip() if proc.returncode == 0 else ""

    require(git("rev-parse", "--show-toplevel") == str(root), "Verify the project checkout root")
    result.update(branch=git("branch", "--show-current"), revision=git("rev-parse", "--verify", "HEAD"))
    raw = git("config", "--local", "--get", "remote.origin.url")
    url = urlsplit(re.sub(r"^git@([^:]+):", r"ssh://\1/", raw))
    # Never echo a raw origin or its user information, query or fragment.
    if url.hostname and re.fullmatch(r"[A-Za-z0-9.-]+", url.hostname):
        result["origin_host"] = url.hostname
        slug = url.path.strip("/").removesuffix(".git")
        if url.hostname == "github.com" and links.valid_repo(slug):
            result["github_repository"] = slug
    return result


def propose(a):
    root = a.project_root.resolve(strict=True)
    facts = discover(root)
    folder = Path(os.path.abspath(a.folder))
    require(not folder.is_symlink() and folder.resolve() == folder, "Use a direct private path")
    fresh = not folder.exists()
    source = ROOT / "templates" if fresh else folder
    if fresh:
        require(folder.parent.is_dir() and root not in folder.parents, "Use an existing private parent outside the project")
    else:
        require(folder.is_dir() and all(local_file(folder, name) for name in (PROFILE, POLICY)),
                "Expected an existing private profile and policy")
    original, _ = config(source)
    policy = read(source / POLICY)
    base = [digest((source / name).read_bytes()) for name in (PROFILE, POLICY)]
    p = copy.deepcopy(original)
    settings = read(a.settings) if a.settings else {}
    choices = settings.pop("integrations", {})
    status_explicit = "task_status" in settings
    status = settings.pop("task_status", None)
    if "source_graph_check" in settings:
        p["source_graph_check"] = source_graph_check({"source_graph_check": settings.pop("source_graph_check")})
    if "resource_limits" in settings:
        update = settings.pop("resource_limits")
        resource_limits({"resource_limits": update})
        p["resource_limits"] = {**resource_limits(original), **update}
    inventory = read(a.inventory) if a.inventory else {}
    require(isinstance(choices, dict) and set(choices) | set(inventory) <= set(links.SCOPES),
            "Unknown capability")
    items = links.routes(p)
    pending = []
    if fresh:
        p.update(project=root.name, repository=facts.get("github_repository", str(root)), branch=facts.get("branch", ""))
        for field, names in [("entry", ["AGENTS.md", "CLAUDE.md"]),
                             ("index", ["PROJECT-KNOWLEDGE.md", "docs/knowledge/README.md",
                                        "docs/project-knowledge/README.md"])]:
            found = [f for f in names if f in facts["found"]]
            if len(found) == 1:
                p["knowledge"][field] = found[0]
        if "revision" in facts:
            provider = {"github.com": "github", "gitlab.com": "gitlab"}.get(facts.get("origin_host"), "git")
            items["source_control"] = links.route(provider)
    else:
        if Path(p["repository"]).is_absolute():
            require(Path(p["repository"]).resolve() == root, "Project root differs from the profile")
        if "github_repository" in facts and items["source_control"]["provider"] == "github":
            require(p["repository"].removeprefix("https://github.com/").rstrip("/") == facts["github_repository"],
                    "Project repository differs from the profile")
        require(not settings, "Reconfigure integrations only. Use separate setup for host or project changes.")
    require(set(settings) <= {"host", "project", "branch", "repository", "workflow", "knowledge", "ui"},
            "Unexpected profile setting")
    for k, value in settings.items():
        if isinstance(p[k], dict):
            require(isinstance(value, dict) and set(value) <= set(p[k]), "Unknown field in " + k)
            p[k].update(value)
        else:
            p[k] = value

    for key, options in inventory.items():
        require(isinstance(options, list) and all(isinstance(o, dict) and set(o) <= {"provider", "target"}
                and text(o.get("provider")) and isinstance(o.get("target", ""), str) for o in options),
                "Use a list of provider and target candidates")
        if fresh and key not in choices and options and items[key]["requirement"] != "disabled":
            if len(options) == 1:
                choices[key] = options[0]
            elif items[key]["requirement"] == "required":
                items[key] = links.route("")
    for key, selection in choices.items():
        require(isinstance(selection, dict) and set(selection) <= {"provider", "target", "requirement"},
                "Unknown provider setting")
        level = selection.get("requirement", items[key]["requirement"])
        items[key] = links.route(selection.get("provider", ""), level, selection.get("target", ""))
    if choices:
        p["integrations"] = items
    task = items[links.TASK]
    if not status_explicit and task == links.tracker(original):
        status = original.get("task_status")
    if status is None:
        p.pop("task_status", None)
    else:
        p["task_status"] = status
    if task != links.tracker(original) or items["source_control"] != links.routes(original)["source_control"]:
        if task["provider"] == links.NATIVE:
            p["issue"] = dict(source="github", write_mode="disabled", trusted_authors=[], milestone_policy="")
        elif "issue" in p:
            p["issue"]["write_mode"] = "disabled"
    validate(p, policy)
    for key in ("project", "host", "repository", "branch"):
        if not text(p[key]):
            pending.append("Confirm " + key)
    if not text(p["workflow"]["name"]):
        pending.append("Select the project workflow or Agent Handoff for built-in coordination")
    for key, item in items.items():
        if item["requirement"] == "required" and not text(item["provider"]):
            pending.append("Select " + key)
    if task["provider"] == links.NATIVE and not links.valid_repo(task["target"]):
        pending.append("Select GitHub Issues repository")
    if task["provider"] == links.LOCAL:
        path = Path(task["target"])
        require(path.resolve() == path and path.is_dir() and folder != path and folder not in path.parents,
                "Select an existing separate task directory without links")
    if fresh:
        changes = {PROFILE: p, POLICY: policy}
    else:
        changes = {k: {"from": links.routes(original)[k], "to": v} for k, v in items.items()
                   if v != links.routes(original)[k]}
        if source_graph_check(p) != source_graph_check(original):
            changes["source_graph_check"] = {"from": source_graph_check(original), "to": source_graph_check(p)}
        if resource_limits(p) != resource_limits(original):
            changes["resource_limits"] = {"from": resource_limits(original), "to": resource_limits(p)}
        if p.get("task_status") != original.get("task_status"):
            changes["task_status"] = {"from": original.get("task_status"), "to": p.get("task_status")}
        if p.get("issue") != original.get("issue"):
            changes["issue"] = p["issue"]
        if not changes:
            p = original
        elif "integrations" not in original and choices:
            changes["integrations"] = items
    report = dict(mode="fresh" if fresh else "reconfigure", discovery=facts, candidates=inventory,
                  private_directory=str(folder), changes=changes, pending=pending,
                  files=list(changes) if fresh else [PROFILE] if changes else [],
                  limits="Private configuration only. No grants, task migration or service writes.")
    if task["provider"] and task["provider"] not in (links.CHAT, links.LOCAL) and not status:
        report["status_gap"] = "Confirm how to mark active and done, including any issue closure. No automatic writes."
    report["review_id"] = identity([report, base, p])
    return report, p, policy, base


def apply(a):
    report, p, policy, base = propose(a)
    require(not report["pending"] and report["changes"], "Resolve choices or review unchanged setup")
    require(report["review_id"] == a.approved_id and text(a.approval_ref), "Missing or stale approval")
    if report["mode"] == "fresh":
        a.folder.mkdir(mode=0o700)
        save(a.folder / POLICY, policy)
        save(a.folder / PROFILE, p)
    else:
        with tempfile.TemporaryDirectory(dir=a.folder) as tmp:
            new = Path(tmp) / PROFILE
            save(new, p)
            require(base == [digest((a.folder / name).read_bytes()) for name in (PROFILE, POLICY)],
                    "Profile or policy changed. Reconcile.")
            os.replace(new, a.folder / PROFILE)
    require(config(a.folder) == validate(p, policy), "Readback failed. Inspect before retrying.")
    return {"updated": report["files"], "next": "Run scoped Doctor and verify the selected routes"}


def attested(proof, context, key):
    try:
        row = proof["probes"][key]
        stamp = dt.datetime.fromisoformat(row["observed"].replace("Z", "+00:00"))
        age = dt.datetime.now(dt.timezone.utc) - stamp
        return (proof["context"] == context and dt.timedelta() <= age <= dt.timedelta(hours=24)
                and row["status"] == "PASS" and text(row["proof"]))
    except (KeyError, ValueError, TypeError, AttributeError):
        return False


def doctor(a):
    p, fp = config(a.folder)
    root = a.project_root.resolve(strict=True)
    facts = discover(root)
    items = links.routes(p)
    task = items[links.TASK]
    scope = set(a.need)
    if a.design:
        scope.add("design")
    if a.ui or "design" in scope or any(map(suggests_ui, a.changed)):
        scope.add("browser")
    if a.notify:
        scope.add("communication")
    coordination = providers.diagnose(p, a)
    knowledge = {k: digest((root / rel).read_bytes()) for k in ("entry", "index")
                 for rel in [p["knowledge"][k]] if local_file(root, rel)}
    ctx = dict(project=p["project"], host=p["host"], configuration=fp, root=str(root),
               revision=a.rev, scope=sorted(scope), resume=a.resume, changed=sorted(set(a.changed)),
               coordination=coordination["routes"], knowledge=knowledge)
    proof = read(a.proof) if a.proof else {}
    checks = {}
    for key, item in items.items():
        if item["requirement"] != "required" and key not in scope:
            checks[key] = "DISABLED" if item["requirement"] == "disabled" else "OUT_OF_SCOPE"
        elif not text(item["provider"]) or item["requirement"] == "disabled":
            checks[key] = "BLOCKED"
        else:
            checks[key] = "PENDING"
    if task["provider"] == links.CHAT:
        checks[links.TASK] = "SESSION_ONLY"
    if task["provider"] == links.NATIVE and not links.valid_repo(task["target"]):
        checks[links.TASK] = "BLOCKED"
    if task["provider"] == links.LOCAL:
        path = Path(task["target"])
        if path.resolve() != path or not path.is_dir():
            checks[links.TASK] = "BLOCKED"
    if task["provider"] not in (links.CHAT, links.LOCAL):
        checks["task-status"] = "PENDING"
    if a.resume:
        checks["recovery-drill"] = "BLOCKED" if task["provider"] == links.CHAT else "PENDING"
    if not all(text(p[k]) for k in ("project", "host", "repository", "branch")) or not text(a.rev):
        checks["profile"] = "BLOCKED"
    if facts.get("revision", a.rev) != a.rev or (Path(p["repository"]).is_absolute() and
                                                Path(p["repository"]).resolve() != root):
        checks["checkout"] = "BLOCKED"
    if items["source_control"]["provider"] == "github" and "github_repository" in facts:
        if p["repository"].removeprefix("https://github.com/").rstrip("/") != facts["github_repository"]:
            checks["checkout"] = "BLOCKED"
    if checks["browser"] == "PENDING" and not p["ui"]["viewports"]:
        checks["viewports"] = "BLOCKED"
    w = p["workflow"]
    if (w["name"] != "Agent Handoff" and not all(text(w[k]) for k in
            ("name", "version", "source", "pin", "setup", "validation", "runtime", "rules"))) or (
            w["name"] == "AI SDLC Workflow" and
                               (w["version"] not in WORKFLOW_PINS or WORKFLOW_PINS[w["version"]] != w["pin"])):
        checks["workflow-execution"] = "BLOCKED"
    if len(knowledge) != 2:
        checks["knowledge-review"] = "BLOCKED"
    if coordination["verdict"] == "HOLD":
        checks["coordination"] = "BLOCKED"
    for k in ("policy", "knowledge-review", "workflow-execution", "independent-review", "host-execution"):
        checks.setdefault(k, "PENDING")
    if any(v is not None for v in resource_limits(p).values()):
        checks.setdefault("resource-budget", "PENDING")
    rules = automation(a.folder)
    if rules.get("mode") == "autonomous":
        for key in AUTO_PROBES:
            checks.setdefault(key, "PENDING")
        for key in automation_gaps(p, rules):
            checks[key] = "BLOCKED"
    for k in checks:
        if checks[k] == "PENDING":
            checks[k] = "ATTESTED" if attested(proof, ctx, k) else "UNVERIFIED"
    graph_mode = source_graph_check(p)
    if graph_mode != "unconfigured":
        for key in GRAPH_PROBES:
            checks[key] = ("ATTESTED" if attested(proof, ctx, key) else
                           "FALLBACK" if graph_mode == "optional" else "UNVERIFIED")
    gaps = [k for k, state in checks.items() if state in ("BLOCKED", "UNVERIFIED")]
    verdict = "HOLD" if "BLOCKED" in checks.values() else "PARTIAL" if gaps else "CHECKS_MET"
    return dict(verdict=verdict, context=ctx, checks=checks, routes=items, gaps=gaps,
                resource_limits=resource_limits(p), source_graph_check=graph_mode,
                task_status=links.status_mapping(p) or "No automated status mapping",
                next="Inspect " + gaps[0] if gaps else "Review the evidence and authority for the next action",
                limits="Read-only. Attestations are self-reported. No write permission or live access inferred.")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    modes = parser.add_subparsers(dest="command", required=True)
    for name in ("propose", "apply", "doctor"):
        cmd = modes.add_parser(name)
        cmd.add_argument("folder", type=Path)
        cmd.add_argument("--project-root", required=True, type=Path)
        if name != "doctor":
            cmd.add_argument("--settings", type=Path)
            cmd.add_argument("--inventory", type=Path)
        if name == "apply":
            cmd.add_argument("--approved-id", required=True)
            cmd.add_argument("--approval-ref", required=True)
    cmd = modes.choices["doctor"]
    cmd.add_argument("--runtime-root", type=Path)
    cmd.add_argument("--rev", required=True)
    cmd.add_argument("--proof", type=Path)
    cmd.add_argument("--changed", nargs="+", default=[])
    cmd.add_argument("--need", action="append", choices=links.SCOPES, default=[])
    for flag in ("resume", "ui", "design", "notify"):
        cmd.add_argument("--" + flag, action="store_true")
    a = parser.parse_args()
    if a.command == "doctor":
        result = doctor(a)
    elif a.command == "propose":
        result = propose(a)[0]
    else:
        result = apply(a)
    print(json.dumps(result, indent=2, ensure_ascii=False))
    return 2 if result.get("pending") or result.get("gaps") else 0


if __name__ == "__main__":
    try:
        sys.exit(main())
    except (ValueError, OSError, TypeError, AttributeError, KeyError, subprocess.SubprocessError) as exc:
        sys.exit(str(exc) if type(exc) == ValueError else "Check the private profile, selected paths and inputs")
