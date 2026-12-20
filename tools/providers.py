"""Read a single approved local adaptation. No network, subprocess or persistent state."""
import json
import re
from pathlib import Path

from operate import digest, distinct, require, text


# Two coordination stages, independent of provider names or upstream skill locations.
CAPABILITY = {"brainstorm": "brainstorm", "improve": "debug"}
OUTPUT = {
    "brainstorm": "Return known facts, unresolved decisions, tradeoffs and one recommended question.",
    "improve": "Return expected vs observed behavior, evidence, counterevidence, cause or uncertainty, "
               "responsible layer and one proposed correction with a replay and control.",
}
LIMITS = ("Use only the supplied, approved context. Return findings to the coordinating agent in memory. "
          "No file edits, commands, network, external messages, extra skills, approvals or stage changes.")


def options(parser):
    parser.add_argument("--assist", action="store_true", help="Consult an optional approved adaptation")
    parser.add_argument("--project-root", type=Path)
    parser.add_argument("--runtime-root", type=Path)


def settings(profile):
    policy = profile.get("coordination", {})
    require(isinstance(policy, dict) and set(policy) <= {
        *CAPABILITY, "environment", "host_version", "registry_sha256"
    }, "Check coordination settings in the private profile")
    for stage in CAPABILITY:
        require(policy.get(stage, "builtin") in ("builtin", "optional", "required"),
                "Choose builtin, optional or required for " + stage)
    return policy


def local_bytes(root, name):
    require(text(name), "Missing provider path")
    rel = Path(name)
    require(not rel.is_absolute() and ".." not in rel.parts and rel.parts[:1] == (".agents",),
            "Provider path outside .agents")
    path = root / rel
    require(path.resolve(strict=True) == path and path.is_file() and 0 < path.stat().st_size <= 4_000_000,
            "Expected a nonempty local file without symlinks")
    return path.read_bytes()


class AmbiguousBinding(ValueError):
    """A conflicting grant cannot establish whether fallback is permitted."""


def select(profile, policy, args, capability):
    project = getattr(args, "project_root", None)
    runtime = getattr(args, "runtime_root", None)
    require(project and runtime and project.is_dir() and runtime.is_dir(),
            "Supply both authorized roots")
    root = runtime.resolve(strict=True)
    configured = profile["workflow"]["runtime"]
    require(text(configured) and root == Path(configured).resolve(strict=True), "Runtime root mismatch")
    scope = {"capability": capability, "host": profile["host"], "host_version": policy.get("host_version"),
             "environment": policy.get("environment"), "root_scope": str(project.resolve(strict=True))}
    require(all(text(value) for value in scope.values()), "Incomplete host or environment scope")
    raw = local_bytes(root, ".agents/providers.json")
    require(digest(raw) == policy.get("registry_sha256"), "Missing or changed registry pin")
    registry = json.loads(raw, object_pairs_hook=distinct)
    require(isinstance(registry, dict) and registry.get("schema_version") == 1
            and isinstance(registry.get("bindings"), list), "Unsupported provider registry")
    matches = [b for b in registry["bindings"] if isinstance(b, dict)
               and all(b.get(key) == value for key, value in scope.items())]
    require(matches, "No binding for this host, project and capability")
    if len(matches) > 1:
        raise AmbiguousBinding("Conflicting bindings for this host, project and capability")
    return root, matches[0]


def adaptation(root, binding, stage):
    operation = "agent-handoff:" + stage
    require(binding.get("status") == "READY" and binding.get("mode") == "adapted",
            "A READY, reviewed adaptation is required")
    allowed, denied = binding.get("allowed_operations"), binding.get("denied_operations")
    conflicts = {operation, "agent-handoff", "read", CAPABILITY[stage]}
    require(isinstance(allowed, list) and operation in allowed and isinstance(denied, list)
            and all(text(op) and not op.strip().endswith("*") and op.strip().lower() not in conflicts
                    for op in denied), "Missing or conflicting stage permission")
    require(all(text(binding.get(field)) for field in ("source_url", "license", "approval_ref", "smoke_evidence"))
            and re.fullmatch(r"[0-9a-f]{40}|[0-9a-f]{64}", binding.get("revision", "")),
            "Missing provider provenance, approval or smoke evidence")
    entry, adapter = binding["canonical_entry"], binding["adapter_path"]
    deps, hashes = binding["dependency_entries"], binding["dependency_identities"]
    require(isinstance(deps, list) and isinstance(hashes, dict) and len(deps) == len(hashes)
            and set(deps) == set(hashes) and entry not in deps,
            "Incomplete or conflicting dependency identities")
    identities = {entry: binding["content_identity"], **hashes}
    require(adapter in identities and adapter.endswith(".md"), "Adapter must be a reviewed Markdown file")
    for name, expected in identities.items():
        data = local_bytes(root, name)
        require(digest(data) == expected, "Provider content changed since approval")
        if name == adapter:
            instructions = data.decode("utf-8")
            require(text(instructions) and len(data) <= 32768, "Use a concise, self-contained adapter")
    return instructions


def resolve(profile, stage, args, *, inspect_only=False):
    """Inspect only for Doctor. Normal callers validate the idea or explicit request first."""
    policy = settings(profile)
    mode = policy.get(stage, "builtin")
    result = {"stage": stage, "capability": CAPABILITY[stage], "policy": mode, "route": "BUILTIN"}
    if mode == "builtin" or (mode == "optional" and not (inspect_only or getattr(args, "assist", False))):
        return result
    fallback = mode == "optional"
    try:
        root, binding = select(profile, policy, args, CAPABILITY[stage])
        fallback = fallback and binding.get("fallback") == "builtin"
        instructions = adaptation(root, binding, stage)
    except AmbiguousBinding as exc:
        result.update(route="BLOCKED", reason=str(exc))
        return result
    except (OSError, KeyError, TypeError, ValueError, RuntimeError) as exc:
        result.update(route="FALLBACK" if fallback else "BLOCKED",
                      reason=str(exc) if type(exc) is ValueError else "Check registry, scope and local files")
        return result
    result.update(route="ADAPTED", revision=binding["revision"], adapter_sha256=digest(instructions.encode()))
    if not inspect_only:
        result.update(limits=LIMITS, instructions=instructions, expected_output=OUTPUT[stage])
    return result


def diagnose(profile, args):
    routes = [resolve(profile, stage, args, inspect_only=True) for stage in CAPABILITY]
    verdict = ("HOLD" if any(r["route"] == "BLOCKED" for r in routes)
               else "PARTIAL" if any(r["route"] == "FALLBACK" for r in routes) else "CHECKS_MET")
    return {"verdict": verdict, "routes": routes, "limits": "Routing only. No skill invoked or approval granted."}
