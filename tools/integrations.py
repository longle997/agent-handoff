"""Project capability routing. Provider names are data and never executed."""
import re
from pathlib import Path

TASK = "task_management"
SCOPES = {"source_control": "required", TASK: "required", "browser": "task-dependent",
          "design": "task-dependent", "files": "optional", "communication": "disabled"}
NATIVE = "github-issues"
LOCAL = "local-markdown"
CHAT = "conversation"
SLUG = r"[A-Za-z0-9][A-Za-z0-9_-]{0,99}"
REPO = r"[\w.-]+/[\w.-]+"


def route(provider, requirement="required", target=""):
    return dict(provider=provider, requirement=requirement, target=target)


def routes(profile):
    if "integrations" in profile:
        return profile["integrations"]
    # Preserve the exact bytes and evidence fingerprint of v1.5 profiles.
    old = profile["services"]
    if profile["issue"]["source"] != "github" or old["backlog"] != "GitHub Issues":
        raise ValueError("Unknown legacy tracker. Select integrations explicitly.")
    repo = profile["repository"].removeprefix("https://github.com/").rstrip("/")
    notify = old["notifications"]
    return {"source_control": route("github"), TASK: route(NATIVE, target=repo),
            "browser": route(old["browser"], "task-dependent"),
            "design": route(old["design"], "task-dependent"),
            "files": route("", "optional"),
            "communication": route("", "disabled") if notify.lower().strip() == "conversation only"
            else route(notify, "task-dependent")}


def tracker(profile):
    return routes(profile)[TASK]


def valid_repo(name):
    return re.fullmatch(REPO, name, re.ASCII) and all(p not in (".", "..") for p in name.split("/"))


def validate(profile):
    items = routes(profile)
    if not isinstance(items, dict) or set(items) != set(SCOPES):
        raise ValueError("Expected capabilities: " + ", ".join(SCOPES))
    for key, item in items.items():
        if not isinstance(item, dict) or set(item) != {"provider", "target", "requirement"}:
            raise ValueError("Expected provider, target and requirement for " + key)
        if not all(isinstance(s, str) and s.strip() == s and s.isprintable() for s in item.values()):
            raise ValueError("Invalid settings for " + key)
        level = item["requirement"]
        if level not in ("required", "optional", "disabled", "task-dependent"):
            raise ValueError("Unknown requirement for " + key)
        if key in (TASK, "source_control") and level != "required":
            raise ValueError("Select a task mode and source, including for local work")
        if level == "disabled" and (item["provider"] or item["target"]):
            raise ValueError("Clear disabled capability " + key)
    task = items[TASK]
    name, target = task["provider"], task["target"]
    if name == NATIVE:
        if target and not valid_repo(target):
            raise ValueError("Use owner/repository for GitHub Issues")
        issue = profile["issue"]
        if (issue["source"] != "github" or issue["write_mode"] not in
                ("disabled", "delivery-only", "approved-milestones") or
                not isinstance(issue["trusted_authors"], list) or not isinstance(issue["milestone_policy"], str)):
            raise ValueError("Check GitHub issue policy")
    elif name == LOCAL:
        if not Path(target).is_absolute() or ".." in Path(target).parts:
            raise ValueError("Select an absolute local task directory")
    elif name == CHAT:
        if target:
            raise ValueError("Conversation mode has no persistent target")
    elif bool(name) != bool(target):
        raise ValueError("Choose a task provider and its exact project target")


def task_id(profile, value, allow_new=False):
    """Use tracker-scope#key for host bridges. Keep the legacy GitHub syntax."""
    task = tracker(profile) if profile is not None else None
    name = task["provider"] if task else NATIVE
    if not name or not isinstance(value, str):
        raise ValueError("Select a task provider and identifier")
    if name == CHAT:
        if value != CHAT:
            raise ValueError("Use conversation for session-only previews")
        return value
    if name == LOCAL:
        if not re.fullmatch(SLUG + r"\.md", value):
            raise ValueError("Use a simple Markdown filename")
        return value
    scope, _, key = value.rpartition("#")
    if not scope or (task and scope != task["target"]):
        raise ValueError("Target differs from the selected task project")
    if name == NATIVE and not valid_repo(scope):
        raise ValueError("Use owner/repository")
    if not (allow_new and key == "new") and (key == "new" or not re.fullmatch(
            r"[1-9][0-9]*" if name == NATIVE else SLUG, key)):
        raise ValueError("Use the scoped task key or #new for a new brief")
    return key
