"""Evaluate one host event using the private profile. No source, tracker or provider writes."""
import argparse
import json
import os
from pathlib import Path
import sys
import tempfile

import acceptance
import autonomy
import integrations
import operate


def require(ok, reason):
    if not ok:
        raise ValueError(reason)


def approved_plan(path):
    require(path.is_file() and not path.is_symlink(), "Expected a regular plan")
    lines = path.read_bytes().splitlines(keepends=True)
    markers = [line.rstrip(b"\r\n") for line in lines]
    start, end = b"<!-- PLAN-CONTRACT-START -->", b"<!-- PLAN-CONTRACT-END -->"
    require(markers.count(start) == markers.count(end) == 1 and markers.index(start) < markers.index(end),
            "Expected one plan contract")
    return operate.digest(b"".join(lines[markers.index(start)+1:markers.index(end)]))


def evaluate(folder, grant, facts, action, brief, plan):
    profile, fingerprint = operate.config(folder)
    rules = operate.automation(folder)
    require(autonomy.policy(rules), "Interactive mode")
    gaps = operate.automation_gaps(profile, rules)
    require(not gaps, "Doctor gaps: " + ", ".join(gaps))
    integrations.task_id(profile, grant["task"])
    require(brief.is_file() and not brief.is_symlink(), "Expected regular approved brief")
    content = brief.read_bytes()
    require(list(acceptance.from_brief(content.decode("utf8"))) == grant["acs"], "AC drift")
    expected = dict(configuration=fingerprint, project=profile["project"], repository=profile["repository"],
                    base=profile["branch"], workflow_pin=profile["workflow"]["pin"], brief=operate.digest(content),
                    plan=approved_plan(plan))
    require(all(facts[k] == v for k, v in expected.items()), "Profile, brief or plan changed")
    if facts["ui"] == "U0":
        require(not any(operate.suggests_ui(path) for path in grant["paths"]), "Reassess visible changes")
    if facts.get("trigger") == "schedule":
        require(operate.read(folder / operate.POLICY)["scheduled_runs"], "Schedule disabled")
    else:
        require(facts["trigger"] in ("manual", "event"), "Unknown trigger")
    require(operate.text(facts["writer"]), "Supply the exclusive host run identity")
    result = autonomy.gate(rules, grant, facts, action)
    result["grant_digest"] = operate.digest(json.dumps(grant, sort_keys=True).encode())
    result["configuration"] = fingerprint
    return result


def reserve(folder, result, facts, release=False):
    """Cooperating processes must share this one durable private folder."""
    require(folder.resolve() == folder.absolute(), "Use a direct profile path")
    ledger = folder / "dispatch.json"
    lock = folder / ".dispatch.lock"
    with lock.open("x"):
        pass
    try:
        require(not ledger.is_symlink(), "Invalid dispatch ledger")
        data = operate.read(ledger) if ledger.exists() else {"active": None, "events": [], "completed": []}
        active = data["active"]
        require(isinstance(data["completed"], list) and facts["task"] not in data["completed"],
                "Task already delivered")
        identity = [facts["task"], facts["event_ref"], result["action"], release]
        key = operate.digest(json.dumps(identity).encode())
        require(isinstance(data["events"], list) and key not in data["events"], "Duplicate event")
        require(operate.config(folder)[1] == result["configuration"], "Configuration changed")
        if result["action"] == "claim":
            require(active is None and not release, "Writer already active or invalid release")
            active = dict(task=facts["task"], owner=facts["actor"], claim_ref=key, writer=facts["writer"],
                          grant_digest=result["grant_digest"],
                          configuration=result["configuration"], retries=facts["retries"])
        else:
            require(active and active["task"] == facts["task"] and active["owner"] == facts["actor"]
                    and active["claim_ref"] == facts["claim_ref"]
                    and active["configuration"] == result["configuration"], "Conflicting or missing writer")
            require(active["grant_digest"] == result["grant_digest"], "Task scope changed")
            require("finish" not in active or release or result["action"] == "resume",
                    "Reconcile pending completion before further action")
            if active["writer"] != facts["writer"]:
                require(result["action"] == "resume" and facts["previous_writer_stopped"] is True
                        and facts["previous_writer"] == active["writer"], "Reconcile prior writer before resume")
                active["writer"] = facts["writer"]
            require(facts["retries"] == active["retries"], "Reconcile retry counter")
            if result["action"] == "repair":
                active["retries"] += 1
        if result["action"] == "finish" and not release:
            active["finish"] = facts["tracker_action_ref"]
        if release:
            require(result["action"] == "finish" and facts["done_verified"] is True
                    and active.get("finish") == facts["tracker_action_ref"]
                    and operate.text(facts["done_receipt"]), "Confirm Done readback before release")
            data["completed"].append(facts["task"])
        data.update(active=None if release else active)
        data["events"].append(key)
        fd, name = tempfile.mkstemp(dir=folder)
        try:
            with os.fdopen(fd, "w", encoding="utf8") as out:
                json.dump(data, out)
                out.flush()
                os.fsync(out.fileno())
            os.replace(name, ledger)
            require(operate.read(ledger) == data, "Ledger readback failed")
        finally:
            Path(name).unlink(missing_ok=True)
        result.update(claim_ref=active["claim_ref"], retries=active["retries"],
                      decision="released" if release else "reserved")
        return result
    finally:
        lock.unlink()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action", choices=autonomy.ACTIONS)
    for key in ("folder", "grant", "observations", "brief", "plan"):
        parser.add_argument(key, type=Path)
    group = parser.add_mutually_exclusive_group()
    group.add_argument("--reserve", action="store_true")
    group.add_argument("--release", action="store_true")
    a = parser.parse_args()
    facts = autonomy.read(a.observations)
    result = evaluate(a.folder, autonomy.read(a.grant), facts, a.action, a.brief, a.plan)
    if a.reserve or a.release:
        result = reserve(a.folder, result, facts, a.release)
    print(json.dumps(result))


if __name__ == "__main__":
    try:
        main()
    except (OSError, ValueError, TypeError, KeyError, AttributeError) as exc:
        print(json.dumps(dict(decision="hold", reason=str(exc))))
        sys.exit(2)
