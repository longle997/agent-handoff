"""Offline v1 contract. Validate trusted host observations. Never execute actions or grant access."""
import argparse
import datetime as dt
import json
from pathlib import Path
import re
import sys

ACTIONS = ("claim", "activate", "resume", "build", "repair", "commit", "push", "open_pr", "report", "finish")
DELIVERY = ("commit", "push", "open_pr", "report", "finish")
STATES = {
    "claim": ("ready",), "activate": ("ready",),
    "resume": ("in_progress", "verification", "in_review", "blocked"),
    "build": ("in_progress",), "repair": ("in_progress", "verification", "in_review"),
    "commit": ("verification",), "push": ("verification",),
    "open_pr": ("verification",), "report": ("verification", "in_review"), "finish": ("in_review",)
}
DISABLED = {"mode": "interactive"}
BIND = ("project", "repository", "actor", "base", "policy_ref", "configuration", "task",
        "plan", "brief", "approval_ref", "branch", "base_revision", "workflow_pin")


def check(ok, reason):
    if not ok:
        raise ValueError(reason)


def present(s):
    return isinstance(s, str) and s.isprintable() and s.strip() == s and s.lower() not in (
        "", "none", "unknown", "pending", "unverified", "tbd", "n/a", "...")


def items(values):
    return (isinstance(values, list) and bool(values) and all(map(present, values))
            and len(set(values)) == len(values))


def policy(p):
    if p == DISABLED:
        return False
    check(isinstance(p, dict) and set(p) == {"mode", "actor", "policy_ref", "branch_prefix",
          "actions", "risks", "max_retries", "expires"}, "Invalid automation settings")
    check(p["mode"] == "autonomous" and present(p["actor"]) and present(p["policy_ref"]), "Missing policy")
    check(items(p["actions"]) and set(p["actions"]) <= set(ACTIONS), "Unsupported action")
    check(items(p["risks"]) and set(p["risks"]) <= {"low", "medium"}, "Unsupported risk")
    check(re.fullmatch(r"[A-Za-z0-9_-]+/", p["branch_prefix"]), "Use one feature branch prefix")
    check(type(p["max_retries"]) is int and 0 <= p["max_retries"] <= 3, "Invalid retry limit")
    expiry = dt.datetime.fromisoformat(p["expires"].replace("Z", "+00:00"))
    check(expiry.tzinfo and expiry > dt.datetime.now(dt.timezone.utc), "Expired or undated policy")
    return True


def path_ok(path):
    return (present(path) and not any(x in path for x in "\\:*?[]") and
            all(part not in ("", ".", "..") and not part.endswith((" ", ".")) for part in path.split("/")))


def gate(p, grant, now, action):
    check(policy(p), "Interactive mode")
    check(action in ACTIONS and action in p["actions"] and items(grant["actions"]) and
          action in grant["actions"] and set(grant["actions"]) <= set(p["actions"]), "Action outside grant")
    for key in BIND:
        check(present(grant[key]) and grant[key] == now[key], "Missing or changed " + key)
    check(all(p[k] == grant[k] for k in ("actor", "policy_ref")), "Policy or actor changed")
    check(now["stage"] in STATES[action], "Task stage does not permit action")
    branch = grant["branch"]
    check(branch != grant["base"] and branch.startswith(p["branch_prefix"]) and
          re.fullmatch(r"[a-zA-Z0-9_-]+", branch[len(p["branch_prefix"]):]), "Invalid task branch")
    check(now["approved_sections"] == ["intent", "spec", "plan"], "Missing confirmed product decisions")
    check(grant["risk"] in p["risks"] and now["risk"] == grant["risk"], "Reassess risk")
    check(grant["ui"] in ("U0", "U1", "U2") and now["ui"] == grant["ui"], "Reassess UI impact")
    check(items(grant["paths"]) and all(map(path_ok, grant["paths"])), "Require exact relative paths")
    for path in grant["paths"]:
        parts = path.lower().split("/")
        check(not set(parts) & {".git", ".github", ".agents", ".gitlab", "migrations", "secrets", "auth"}
              and not parts[-1].startswith(".env") and parts[-1] not in
              {"package.json", "package-lock.json", "pyproject.toml", "requirements.txt", ".gitlab-ci.yml"},
              "Sensitive or configuration path needs interactive review")
    paths = now["paths"]
    check(isinstance(paths, list) and (not paths or items(paths)) and set(paths) <= set(grant["paths"]),
          "Scope drift")
    check(items(grant["acs"]) and all(re.fullmatch(r"AC-(?:0[1-9]|[1-9][0-9]+)", k) for k in grant["acs"]), "Missing ACs")
    check(items(grant["checks"]), "Missing checks")
    check(present(now["doctor_ref"]), "Missing Doctor evidence")
    for flag in ("human_gates_met", "approved", "current", "eligible", "dependencies_ready", "doctor_ready", "budget_ok",
                 "ordinary_change", "branch_safe", "reconciled", "no_pending_write", "running_allowed"):
        check(now[flag] is True, "Missing prerequisite: " + flag)
    check(now["event"] in ("ready", "resume", "work", "ci", "merged") and present(now["event_ref"]),
          "Unknown event")
    if action == "claim":
        check(now["event"] == "ready", "Expected ready event")
        check(now["unclaimed"] is True, "Already claimed")
    else:
        check(present(now["claim_ref"]) and now["owner"] == p["actor"], "Missing exclusive ownership")
    check(type(now["retries"]) is int and 0 <= now["retries"] <= p["max_retries"], "Repair limit exceeded")
    if action == "repair":
        check(now["retries"] < p["max_retries"] and now["repairable"] is True and present(now["failure_ref"]),
              "Repair unavailable")
    if action == "resume":
        check(now["event"] == "resume" and present(now["checkpoint_ref"]), "Missing recovery identity")
    if action == "finish":
        check(now["event"] == "merged", "Verified merge event required")
    if action in ("build", "repair") + DELIVERY:
        check(now["active_verified"] is True, "Verify active task status")
    if action in ("activate", "report", "finish"):
        check(present(now["tracker_action_ref"]) and now["tracker_scope_verified"] is True,
              "Require exact tracker update and mapping")
    result = dict(schema=1, task=now["task"], action=action, decision="eligible", stage=now["stage"],
                  retries=now["retries"], approval_ref=now["approval_ref"])
    if action == "repair":
        result["next_retries"] = now["retries"] + 1
    if action in ("push", "open_pr"):
        check(present(now["prior_receipt"]), "Verify the preceding commit or push")
    if action in DELIVERY:
        proof = now["proof"]
        check(paths and present(now["snapshot"]) and proof["snapshot"] == now["snapshot"]
              and present(now["action_ref"]) and now["delivery_scope_verified"] is True,
              "Require current diff, evidence and exact delivery scope")
        required = set(grant["acs"] + grant["checks"]) | {"independent_review", "diff_review"}
        if grant["ui"] != "U0":
            required.update(("function", "visual_fit", "consistency", "affected_screens", "responsive",
                             "viewed_screenshots", "visual_review"))
        if action in ("report", "finish"):
            required.add("pr")
        if action == "finish":
            required.update(("required_ci", "merged", "delivery_verified"))
        checks = proof["results"]
        check(isinstance(checks, dict) and required <= set(checks), "Missing proof")
        for key, row in checks.items():
            check(row["status"] == "PASS" and present(row["ref"]), "Unverified " + key)
        check(present(proof["reviewer"]) and proof["reviewer"] != p["actor"] and
              proof["independent"] is True and proof["unresolved"] == [], "Independent review required")
        result.update(snapshot=now["snapshot"], evidence={key: row["ref"] for key, row in checks.items()},
                      action_ref=now["action_ref"])
    return result


def unique(pairs):
    data = dict(pairs)
    check(len(pairs) == len(data), "Duplicate field")
    return data


def read(file):
    check(file.is_file() and not file.is_symlink(), "Use a regular file")
    return json.loads(file.read_text(encoding="utf8"), object_pairs_hook=unique)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action", choices=ACTIONS)
    for name in ("policy", "grant", "observations"):
        parser.add_argument(name, type=Path)
    args = parser.parse_args()
    try:
        print(json.dumps(gate(read(args.policy), read(args.grant), read(args.observations), args.action)))
    except (OSError, ValueError, TypeError, KeyError, AttributeError) as error:
        print(json.dumps(dict(decision="hold", reason=str(error))))
        sys.exit(2)
