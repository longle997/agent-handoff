"""In-memory guard for an agent conversation. No storage, tracker writes or permissions."""
import argparse
import hashlib
import json
import re
import sys
from pathlib import Path

import acceptance
import providers
import integrations as links
from operate import config, distinct

ORDER = ("intent", "spec", "plan")
FIELDS = {
    "intent": {"problem": "Problem", "outcome": "Proposed outcome", "affected": "People and systems",
               "constraints": "Constraints", "questions": "Open questions"},
    "spec": {"concerns": "Concerns and decisions", "requirements": "Requirements",
             "design": "Design", "acceptance": "Acceptance"},
    "plan": {"files": "Files that change", "order": "Order of work", "risks": "Risks", "proof": "Proof"},
}
START = "<!-- agent-brief:start -->"
END = "<!-- agent-brief:end -->"

def need(ok, why):
    if not ok:
        raise ValueError(why)

def clean(s):
    need(isinstance(s,str) and 0 < len(s) <= 350 and s == s.strip() and s.isprintable(),
         "Use one concise, nonempty line.")
    need(not any(bad in s for bad in ("<!--","-->","@","/home/","/Users/","file://","sandbox:")),
         "Omit mentions, local paths and hidden markers.")
    return s

def draft_rows(section, data, ids, legacy):
    if "fields" in data:
        values = data["fields"]
        labels = FIELDS[section]
        need("lines" not in data and isinstance(values, dict) and values.keys() == labels.keys(),
             "Supply exactly these fields for " + section + ": " + ", ".join(labels))
        rows = []
        for key, label in labels.items():
            value = values[key]
            if key == "acceptance" and not (legacy and isinstance(value, str)):
                criteria, ids = acceptance.table(value, clean)
                rows.extend(criteria)
            elif key == "proof" and ids:
                rows.append(f"**{label}** — {acceptance.proof(value, ids, clean)}")
            else:
                rows.append(f"**{label}** — {clean(value)}")
        return rows, ids
    need(legacy, "Use named fields with acceptance criteria. Reserve --legacy for old sessions.")
    rows = data.get("lines")
    need(isinstance(rows, list) and 1 <= len(rows) <= (1 if section == "intent" else 3),
         "Use named fields or the legacy line format.")
    return [clean(row) for row in rows], ()


def assemble(parts, structured=False):
    lines = []
    for k in ORDER:
        rows = parts[k]
        body = []
        for i, row in enumerate(rows, 1):
            if structured and k == "spec" and row == acceptance.TITLE:
                body.extend(["", row, ""])
            elif structured and k == "spec" and row.startswith("|"):
                body.append(row)
            else:
                prefix = "- " if structured or k == "spec" else "" if k == "intent" else f"{i}. "
                body.append(prefix + row)
        lines.append("## " + k.title() + "\n\n" + "\n".join(body))
    return "\n\n".join(lines)

def compose(existing, brief):
    """Preserve unrelated text. Decline ambiguous layouts and manual duplicates."""
    need(isinstance(existing,str),"Read the current issue body first.")
    block=START+"\n"+brief+"\n"+END
    if START not in existing and END not in existing:
        outside=existing
        result=existing+("\n\n" if existing else "")+block
    else:
        need(existing.count(START)==existing.count(END)==1 and existing.index(START)<existing.index(END),
             "Ambiguous managed block. Resolve with the owner.")
        before,_,rest=existing.partition(START)
        old,_,after=rest.partition(END)
        need((not before or before.endswith("\n")) and (not after or after.startswith(("\n","\r\n"))),
             "Markers must be on separate lines.")
        outside=before+"\n"+after
        result=before+block+after
    need(not re.search(r"(?im)^\s*(?:#{1,6}\s+|\*\*)(intent|spec(?:ification)?|plan|acceptance criteria|ACs?)\b",outside),
         "Owner-authored sections exist. Prepare a scoped diff for review instead of duplicating them.")
    return result

class Brief:
    def __init__(self, profile=None, args=None, *, legacy=False):
        self.legacy = legacy
        self.ac_ids = ()
        self.profile = profile
        self.args = args
        self.idea=None
        self.decision=None
        self.parts={}
        self.structured=None
        self.approved={}
        self.seen_replies=set()
        self.counter=0
        self.pending=None

    def apply(self,action,**data):
        assistance = None
        if action=="idea":
            need(self.idea is None,"Use a new session for another idea.")
            idea = clean(data.get("text"))
            if self.profile is not None:
                assistance = providers.resolve(self.profile, "brainstorm", self.args)
                need(assistance["route"] != "BLOCKED",
                     "Brainstorming blocked. " + assistance.get("reason", ""))
            self.idea = idea
        elif action=="brainstorm":
            need(self.idea is not None,"Receive the idea first.")
            decision=clean(data.get("decision"))
            if decision!=self.decision:
                self.parts.clear()
                self.ac_ids = ()
                self.approved.clear()
                self.pending=None
            self.decision=decision
        elif action=="draft":
            need(self.decision is not None,"Brainstorm with the developer first.")
            k=data.get("section")
            need(k in ORDER,"Choose intent, spec or plan.")
            idx=ORDER.index(k)
            need(all(key in self.approved for key in ORDER[:idx]),"Confirm earlier drafts first.")
            structured = "fields" in data
            need(idx == 0 or structured == self.structured,
                 "Use the same format throughout, or redraft Intent to change format.")
            rows, ids = draft_rows(k, data, self.ac_ids if k == "plan" else (), self.legacy)
            candidate = {**self.parts, k: rows}
            # Count field labels, AC IDs and content without generated Markdown separators.
            words = sum(1 for name in ORDER[:idx+1] for line in candidate[name]
                        for word in line.split() if word not in {"—", "·", "|", "---", "###"})
            need(words <= 150, "Condense to 150 words across all three sections.")
            self.ac_ids = ids
            self.structured = structured
            for key in ORDER[idx:]:
                self.parts.pop(key,None)
                self.approved.pop(key,None)
            self.parts[k]=rows
            self.counter+=1
            self.pending={"section":k,"revision":self.counter,"lines":list(rows)}
        elif action=="confirm":
            need(self.pending and self.pending["section"]==data.get("section") and
                 type(data.get("revision")) is int and self.pending["revision"]==data["revision"],
                 "Confirmation must match the pending draft.")
            ref=clean(data.get("developer_reply"))
            need(ref not in self.seen_replies,"Use a distinct developer reply per stage.")
            self.seen_replies.add(ref)
            self.approved[self.pending["section"]]=ref
            self.pending=None
        else:
            raise ValueError("Use idea, brainstorm, draft or confirm.")
        result={"confirmed":list(self.approved),"pending":self.pending}
        if assistance:
            result["assistance"] = assistance
        if len(self.approved)==3:
            result["confirmed_description"]=assemble(self.parts, self.structured)
        elif self.pending and self.pending["section"]=="plan":
            result["private_preview"]=assemble(self.parts, self.structured)
        return result

    def prepare(self,target,existing):
        need(len(self.approved)==3,"Unconfirmed brief.")
        links.task_id(self.profile, target, allow_new=True)
        mode = links.tracker(self.profile)["provider"] if self.profile else links.NATIVE
        need(not (target.endswith("#new") or mode in (links.CHAT, links.LOCAL)) or existing=="",
             "For a new task or a session preview supply an empty original.")
        body=assemble(self.parts, self.structured)
        if mode != links.CHAT:
            body=compose(existing,body)
        return {"target":target,"body":body,"base_digest":hashlib.sha256(existing.encode()).hexdigest(),
                "changed":body!=existing,"published":False}

if __name__=="__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--profile", type=Path, help="Private project profile directory")
    cli.add_argument("--legacy", action="store_true", help="Replay pre-v1.8 briefs in their original format")
    providers.options(cli)
    args = cli.parse_args()
    if args.assist and not args.profile:
        cli.error("--assist requires --profile")
    try:
        profile = config(args.profile)[0] if args.profile else None
    except (OSError, ValueError, TypeError, KeyError):
        cli.error("Check the private profile and policy")
    session = Brief(profile, args, legacy=args.legacy)
    for line in sys.stdin:
        try:
            request=json.loads(line, object_pairs_hook=distinct)
            action=request.pop("action")
            out=(session.prepare(**request) if action=="prepare" else session.apply(action,**request))
            print(json.dumps(out,ensure_ascii=False),flush=True)
        except (TypeError,ValueError,KeyError,AttributeError) as exc:
            print(json.dumps({"rejected":str(exc)}),flush=True)
            sys.exit(1)
