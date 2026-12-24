#!/usr/bin/env python3
"""Score propose_hides.py and the name-length baseline against PROTOCOL.md.

Usage:
    python3 proof/eval.py --tune DIR
    python3 proof/eval.py --tune DIR --held-out DIR --keep-only DIR [DIR ...]

--tune / --held-out: repos whose authors set disable-model-invocation (label "hide").
--keep-only: published third-party plugins; every skill in them is labelled "keep".
"""
import argparse
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import propose_hides as rule  # noqa: E402


def load(folder, label=None):
    rows, seen = [], set()
    for path in sorted(pathlib.Path(folder).rglob("SKILL.md")):
        skill = rule.read_skill(path)
        if not skill or not skill["description"] or skill["name"] in seen:
            continue
        seen.add(skill["name"])
        skill["hide"] = label if label is not None else skill["hidden"]
        rows.append(skill)
    if not rows:
        sys.exit(f"could not check: no skill read under {folder}")
    return rows


def measure(rows, proposes):
    tp = sum(1 for r in rows if r["hide"] and proposes(r))
    fp = sum(1 for r in rows if not r["hide"] and proposes(r))
    hide = sum(1 for r in rows if r["hide"])
    keep = len(rows) - hide
    precision = tp / (tp + fp) if tp + fp else 0.0
    recall = tp / hide if hide else 0.0
    f = 1.25 * precision * recall / (0.25 * precision + recall) if tp else 0.0
    return {"n": len(rows), "hide": hide, "keep": keep, "tp": tp, "fp": fp,
            "precision": precision, "recall": recall, "f05": f,
            "false_share": fp / keep if keep else 0.0}


def show(title, rows, n, threshold):
    ours = measure(rows, lambda r: rule.score(r["name"], r["description"])[0] >= threshold)
    base = measure(rows, lambda r: len(r["name"].split("-")) >= n)
    print(f"\n### {title}: {ours['n']} skills, {ours['hide']} labelled hide, {ours['keep']} keep\n")
    print("| rule | proposed | right | wrong | precision | recall | F0.5 | keep skills wrongly proposed |")
    print("|---|---|---|---|---|---|---|---|")
    for label, m in (("propose_hides.py", ours), (f"name has {n}+ words", base)):
        print(f"| {label} | {m['tp'] + m['fp']} | {m['tp']} | {m['fp']} | {m['precision']:.2f} | "
              f"{m['recall']:.2f} | {m['f05']:.2f} | {m['false_share']:.0%} |")
    return ours, base


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--tune", required=True)
    ap.add_argument("--held-out")
    ap.add_argument("--keep-only", nargs="*", default=[])
    args = ap.parse_args()
    tune = load(args.tune)
    ns = {n: measure(tune, lambda r, n=n: len(r["name"].split("-")) >= n)["f05"] for n in range(2, 15)}
    n = max(ns, key=ns.get)
    ts = {t: measure(tune, lambda r, t=t: rule.score(r["name"], r["description"])[0] >= t)["f05"]
          for t in range(0, 6)}
    print(f"Tuning set F0.5 by rule threshold: " + ", ".join(f"{t}: {v:.2f}" for t, v in ts.items()))
    print(f"Best baseline on the tuning set: {n}+ words. Rule threshold in use: {rule.THRESHOLD}.")
    show("Tuning set", tune, n, rule.THRESHOLD)
    if not args.held_out:
        return 0
    own = load(args.held_out)
    others = [r for d in args.keep_only for r in load(d, label=False)]
    passed = True
    for title, rows in (("Held-out, all", own + others), ("Held-out, one author only", own)):
        ours, base = show(title, rows, n, rule.THRESHOLD)
        ok = ours["f05"] >= base["f05"] + 0.05 and ours["false_share"] <= base["false_share"]
        passed = passed and ok
        print(f"\nPass rule on this set: {'met' if ok else 'not met'}")
    if others:
        show("Third-party skills only (all keep)", others, n, rule.THRESHOLD)
    print(f"\n**Result: {'PASS' if passed else 'NOT PASSED'}**")
    return 0


if __name__ == "__main__":
    sys.exit(main())
