"""Task previews, read-only connector snapshots and opt-in local Markdown handoffs."""
import argparse
import json
import os
from pathlib import Path
import sys

import integrations as links
from brief import clean, START, END
from operate import config, digest, distinct, read, require, text

MARK = "\n\n<!-- handoff-v1 "
CLOSE = " -->\n"


def note(data):
    require(isinstance(data, dict) and set(data) <= {"done", "next", "detail", "revision"},
            "Use done, next, revision and optionally detail")
    result = {k: clean(data[k]) for k in ("done", "next", "revision")}
    if "detail" in data:
        result["detail"] = clean(data["detail"])
    return result


def render(item):
    body = "**Done** — " + item["done"] + "\n**Next** — " + item["next"]
    if "detail" in item:
        body += "\n" + item["detail"]
    return body


def location(task, name):
    root = Path(task["target"])
    require(root.is_dir() and root.resolve() == root, "Verify the selected directory")
    path = root / name
    require(path.parent == root and not path.is_symlink(), "Unsafe task file")
    if path.exists():
        require(path.is_file() and path.stat().st_nlink == 1, "Expected a single regular task file")
    return path


def local_history(body, name):
    first, *blocks = body.split(MARK)
    require(first.startswith(START + "\n## Intent\n") and first.endswith("\n" + END)
            and first.count(START) == first.count(END) == 1
            and first.count("\n## Spec\n") == first.count("\n## Plan\n") == 1
            and first.index("\n## Spec\n") < first.index("\n## Plan\n"),
            "Use a confirmed brief preview. Reconcile manual edits.")
    seen = first
    rows = []
    for block in blocks:
        header, sep, content = block.partition(CLOSE)
        meta = json.loads(header, object_pairs_hook=distinct)
        item = note(meta["note"])
        require(sep and meta["target"] == name and meta["previous"] == digest(seen.encode())
                and content == render(item), "Task or checkpoint changed. Reconcile before continuing.")
        rows.append(item)
        seen += MARK + block
    return first, rows


def snapshot(data, task, target, fingerprint):
    require(data.get("configuration") == fingerprint and data.get("provider") == task["provider"]
            and data.get("target") == target, "Profile or task mismatch")
    require(data.get("complete") is True and isinstance(data["activity"], list)
            and text(data["description"]) and text(data["state"]), "Read the complete task and all activity")
    last, later = None, []
    for event in data["activity"]:
        if set(event) == {"checkpoint"}:
            last = note(event["checkpoint"])
            later = []
        else:
            require(set(event) == {"decision"} and text(event["decision"]), "Unrecognized activity")
            later.append(event["decision"])
    return dict(state=data["state"], description=data["description"], last=last, later=later)


def store(path, original, addition):
    # One authorized writer. Append only. Never truncate owner data or retry a failed write.
    flags = os.O_RDWR | getattr(os, "O_NOFOLLOW", 0)
    flags |= os.O_APPEND if original else os.O_CREAT | os.O_EXCL
    with os.fdopen(os.open(path, flags, 0o600), "r+b") as handle:
        require(os.fstat(handle.fileno()).st_nlink == 1 and handle.read() == original,
                "Task changed since preview")
        handle.write(addition)
        handle.flush()
        os.fsync(handle.fileno())
    require(path.read_bytes() == original + addition, "Uncertain result. Inspect the task before retrying.")


def run(a):
    p, fp = config(a.folder)
    task = links.tracker(p)
    mode = task["provider"]
    links.task_id(p, a.target)
    require(text(a.rev), "Supply the current source revision")
    writing = a.command in ("draft", "save")
    require(writing == bool(a.input), "Supply --input only for draft or save")
    if mode == links.CHAT:
        require(not a.snapshot and a.command != "save", "Conversation mode has no storage")
        result = {"state": "SESSION_ONLY", "persistent": False, "next": "Recover decisions from this session"}
        if writing:
            item = note(read(a.input))
            require(item["revision"] == a.rev, "Revision mismatch")
            result["unsynced"] = render(item)
        return result, 2 if a.command == "resume" else 0
    if mode != links.LOCAL:
        require(a.command != "save", "Use the authorized host connector for external writes")
        require(a.snapshot, "Provide a complete connector snapshot")
        state = snapshot(read(a.snapshot), task, a.target, fp)
        state.update(source="offline", next="Re-read live history, decisions, revision and approvals before continuing")
        if writing:
            item = note(read(a.input))
            require(item["revision"] == a.rev and state["state"] == "open" and not state["later"]
                    and item != state["last"], "Reconcile activity, revision, state or duplicate")
            state["unsynced"] = render(item)
        return state, 2 if a.command == "resume" else 0

    require(not a.snapshot, "Local mode reads the selected file directly")
    path = location(task, a.target)
    original = path.read_bytes() if path.exists() else b""
    rows = []
    if path.exists():
        require(original.endswith(b"\n"), "Incomplete file. Inspect before continuing.")
        first, rows = local_history(original[:-1].decode(), a.target)
    if not writing:
        require(original, "Unknown task")
        last = rows[-1] if rows else None
        drift = not last or last["revision"] != a.rev
        return {"description": first, "last": last, "reconcile": drift,
                "next": "Inspect owner decisions, current changes, visual evidence and permissions"}, (
                    2 if drift and a.command == "resume" else 0)
    data = read(a.input)
    if original:
        item = note(data)
        require(item["revision"] == a.rev and item not in rows, "Revision mismatch or duplicate checkpoint")
        meta = dict(target=a.target, previous=digest(original[:-1]), note=item)
        addition = MARK[1:] + json.dumps(meta, sort_keys=True, ensure_ascii=False) + CLOSE + render(item) + "\n"
    else:
        require(data.get("target") == a.target and data.get("published") is False
                and data.get("base_digest") == digest(b""), "Use the prepared brief for this new file")
        body = data["body"]
        require(MARK not in body, "Unexpected checkpoint")
        local_history(body, a.target)
        addition = body + "\n"
    review = digest(json.dumps([fp, a.target, a.rev, digest(original), addition]).encode())
    if a.command == "draft":
        return dict(target=str(path), addition=addition, review_id=review, published=False), 0
    require(p["autonomy_target"] != "L0" and text(a.approval_ref) and a.approved_id == review,
            "Missing, stale or out-of-scope approval")
    require(config(a.folder)[1] == fp, "Profile changed")
    store(location(task, a.target), original, addition.encode())
    return {"saved": str(path), "verified": True}, 0


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("command", choices=("status", "resume", "draft", "save"))
    parser.add_argument("folder", type=Path)
    parser.add_argument("--target", required=True)
    parser.add_argument("--rev", required=True)
    for name in ("input", "snapshot"):
        parser.add_argument("--" + name, type=Path)
    parser.add_argument("--approved-id")
    parser.add_argument("--approval-ref")
    result, code = run(parser.parse_args())
    print(json.dumps(result, ensure_ascii=False, indent=2))
    return code


if __name__ == "__main__":
    try:
        sys.exit(main())
    except (OSError, ValueError, KeyError, TypeError, AttributeError) as exc:
        sys.exit(str(exc) if type(exc) == ValueError else "Inspect the inputs and any attempted save before retrying")
