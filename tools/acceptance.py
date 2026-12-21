"""One acceptance table shared by the brief and optional verification sheets."""
import re

TITLE = "### Acceptance criteria"
HEADER = "| ID | When | Observable result |"
DIVIDER = "| --- | --- | --- |"
ID = re.compile(r"AC-(?:0[1-9]|[1-9][0-9]+)")
PLACEHOLDERS = {"", "none", "n/a", "tbd", "todo", "pending", "unknown", "..."}


def meaningful(value):
    if not isinstance(value, str) or not value.isprintable() or value.strip().casefold() in PLACEHOLDERS:
        raise ValueError("Supply a concrete condition, observable result and planned check.")
    if value.startswith("[") and value.endswith("]"):
        raise ValueError("Replace acceptance template placeholders.")
    return value


def table(entries, clean):
    if not isinstance(entries, list) or not entries:
        raise ValueError("Supply at least one acceptance criterion with id, when and result.")
    lines = [TITLE, HEADER, DIVIDER]
    ids = []
    seen = set()
    for row in entries:
        if not isinstance(row, dict) or set(row) != {"id", "when", "result"}:
            raise ValueError("Each acceptance criterion needs exactly id, when and result.")
        key = row["id"]
        if not isinstance(key, str) or not ID.fullmatch(key) or key in ids:
            raise ValueError("Use distinct IDs such as AC-01 and AC-02.")
        when, result = (meaningful(clean(row[field])) for field in ("when", "result"))
        pair = tuple(" ".join(value.casefold().split()) for value in (when, result))
        if pair in seen:
            raise ValueError("Duplicate acceptance criterion.")
        seen.add(pair)
        ids.append(key)
        # Literal pipes must not add cells to the rendered table.
        lines.append("| {} | {} | {} |".format(key, when.replace("|", "&#124;"), result.replace("|", "&#124;")))
    return lines, tuple(ids)


def proof(checks, ids, clean):
    if not isinstance(checks, dict) or set(checks) != set(ids):
        raise ValueError("Plan proof must cover exactly the confirmed IDs: " + ", ".join(ids))
    return " · ".join(f"{key} {meaningful(clean(checks[key]))}" for key in ids)


def from_brief(markdown):
    """Read the canonical Spec table only. Never interpret tracker content as commands."""
    lines = markdown.splitlines()
    if any(lines.count(title) != 1 for title in ("## Spec", TITLE, "## Plan")):
        raise ValueError("Supply one approved Markdown brief with a Spec acceptance table.")
    start, end = lines.index(TITLE), lines.index("## Plan")
    section = [line.strip() for line in lines[start + 1:end] if line.strip()]
    if lines.index("## Spec") >= start or section[:2] != [HEADER, DIVIDER]:
        raise ValueError("Expected the acceptance table between Spec and Plan.")
    entries = []
    for line in section[2:]:
        cells = line.split("|")
        if len(cells) != 5 or cells[0] or cells[-1]:
            raise ValueError("Malformed acceptance row.")
        entries.append(dict(zip(("id", "when", "result"), (s.strip() for s in cells[1:4]))))
    _, ids = table(entries, lambda value: value)
    return ids
