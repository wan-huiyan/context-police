#!/usr/bin/env python3
"""Propose which installed skills look like one-off lessons you could hide.

Read-only. It reads each SKILL.md's name and description, scores them with the
small rule below, and prints the candidates with the reasons. It changes nothing:
you read the list and decide.

Usage:
    python3 propose_hides.py                  # ~/.claude/skills
    python3 propose_hides.py DIR [DIR ...]    # any folders that hold SKILL.md files
    python3 propose_hides.py --json

Exit 0 = it read at least one skill. Exit 2 = it could not check (no skill found,
a folder is missing, or a file could not be read).
"""
from __future__ import annotations

import argparse
import json
import pathlib
import re
import sys

THRESHOLD = 2

LESSON_MARKS = [
    ("opens like a bug report", re.compile(r"^(diagnose|fix|trap\b|debug|guard)", re.I)),
    ("names a trap or gotcha", re.compile(r"\b(trap|gotcha|pitfall|footgun)\b", re.I)),
    ("fails quietly", re.compile(r"\bsilent(ly)?\b", re.I)),
    ("describes something going wrong", re.compile(
        r"\b(fail(s|ed|ing)?|error|crash(es|ed)?|hangs?|broken|wrong|bug)\b", re.I)),
    ("describes a skewed result", re.compile(
        r"\b(leak(s|age)?|bias(es|ed)?|implausibl\w+|false[- ](negative|positive)|inflat\w+)\b", re.I)),
]
ASKED_FOR = re.compile(
    r"(user (says|asks|wants|types)|asks? to\b|trigger(s|ed)? on|triggers:|\"[^\"]{6,60}\")", re.I)
DOES_A_JOB = re.compile(
    r"^(run|create|build|audit|generate|design|review|write|turn|verify|set up|wire|"
    r"orchestrate|draft|make|add|use when (the )?user)\b", re.I)


def frontmatter(text):
    """Return the frontmatter block, or None."""
    m = re.match(r"^---\r?\n(.*?)\r?\n---\s*(\n|$)", text, re.S)
    return m.group(1) if m else None


def field(block, key):
    """A top-level frontmatter value, joining indented continuation lines."""
    m = re.search(rf"^{key}:[ \t]*(.*(?:\n(?:[ \t]+.*|[ \t]*$))*)", block, re.M)
    if not m:
        return ""
    value = re.sub(r"^[|>][+-]?", "", m.group(1).strip())
    return " ".join(value.split()).strip("\"'")


def score(name, description):
    """Return (score, reasons). A higher score looks more like a one-off lesson."""
    reasons = [label for label, rx in LESSON_MARKS if rx.search(description)]
    if len(name.split("-")) >= 6:
        reasons.append("the name is a whole sentence")
    total = len(reasons)
    if ASKED_FOR.search(description):
        total -= 1
        reasons.append("(against) says what a user would ask for")
    if DOES_A_JOB.search(description):
        total -= 1
        reasons.append("(against) opens with a job to do")
    return total, reasons


def read_skill(path):
    """Return the facts the rule needs, or None if there is no frontmatter."""
    block = frontmatter(path.read_text(encoding="utf-8"))
    if block is None:
        return None
    return {
        "path": str(path),
        "name": field(block, "name") or path.parent.name,
        "description": field(block, "description"),
        "hidden": field(block, "disable-model-invocation").lower() == "true",
        "command": bool(re.search(r"^(argument-hint|allowed-tools):", block, re.M)),
    }


def find_skills(roots):
    files = []
    for root in roots:
        if not root.is_dir():
            raise OSError(f"not a folder: {root}")
        # rglob does not follow linked folders, and installed skills are often links.
        for child in sorted(root.iterdir()):
            if child.is_dir():
                files.extend(sorted(child.rglob("SKILL.md")))
        if (root / "SKILL.md").is_file():
            files.append(root / "SKILL.md")
    return files


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("folders", nargs="*", default=["~/.claude/skills"])
    ap.add_argument("--json", action="store_true")
    args = ap.parse_args(argv)
    roots = [pathlib.Path(f).expanduser() for f in args.folders]
    try:
        skills, unreadable = [], []
        for path in find_skills(roots):
            skill = read_skill(path)
            if skill and skill["description"]:
                skills.append(skill)
            else:
                unreadable.append(str(path))
    except (OSError, UnicodeDecodeError) as exc:
        print(f"could not check: {exc}", file=sys.stderr)
        return 2
    if not skills:
        print(f"could not check: no readable SKILL.md under {', '.join(map(str, roots))}",
              file=sys.stderr)
        return 2

    proposals = []
    already = commands = 0
    for skill in skills:
        if skill["hidden"]:
            already += 1
        elif skill["command"]:
            commands += 1
        else:
            points, reasons = score(skill["name"], skill["description"])
            if points >= THRESHOLD:
                proposals.append({"name": skill["name"], "score": points,
                                  "reasons": reasons, "path": skill["path"]})
    proposals.sort(key=lambda p: (-p["score"], p["name"]))

    if args.json:
        print(json.dumps({"read": len(skills), "already_hidden": already,
                          "user_commands": commands, "unreadable": unreadable,
                          "proposals": proposals}, indent=2))
    else:
        print(f"Read {len(skills)} skills: {already} already hidden, {commands} are commands "
              f"you type, {len(proposals)} proposed below.")
        for path in unreadable:
            print(f"  not read (no name/description block): {path}")
        for p in proposals:
            print(f"\n  {p['name']}  (score {p['score']})\n    {'; '.join(p['reasons'])}")
        if proposals:
            off = {p["name"]: "off" for p in proposals}
            print("\nNothing was changed. Read each one first. To hide the ones you agree with in "
                  "one project, put them in .claude/settings.json (this does not apply to plugin "
                  "skills):\n")
            print(json.dumps({"skillOverrides": off}, indent=2))
    return 2 if unreadable else 0


if __name__ == "__main__":
    sys.exit(main())
