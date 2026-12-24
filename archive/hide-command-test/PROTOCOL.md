# Does the hide command beat a name-length rule? (written before the command)

Date: 2026-12-23. This file is committed before `propose_hides.py` exists, so the pass rule
cannot be adjusted to the result.

## Question
From a skill's name and description alone, can a small rule pick out the one-off lessons
that are safe to hide, better than "hide every skill with a long name"?

## Labels
The labels were made before this test and not by it. A skill counts as "hide" when its author
set `disable-model-invocation: true`, and "keep" otherwise. The flag is removed from the text
the rule sees.

- Tuning set: the skills in `wan-huiyan/overnight-workflows`.
- Held-out set: the skills in `wan-huiyan/agent-traffic-control` at 3a0bddfa, plus published
  third-party plugins (all labelled "keep": their authors ship them to be called).

The rule and both thresholds are fixed on the tuning set. The held-out set is scored once.

## Baseline
Hide a skill when its name has N or more hyphen-separated words. N is the value with the best
score on the tuning set.

## Pass rule
Score = F0.5 of the "hide" proposals (precision counts twice as much as recall, because hiding
a useful skill is the costly mistake). The command passes only if, both on the whole held-out
set and on the agent-traffic-control part alone:

1. its score is at least 0.05 above the baseline's, and
2. it wrongly proposes no larger a share of "keep" skills than the baseline does.

Otherwise the result is a tie or a loss and is reported as one.

## Known weaknesses
- The flags in the two tuning and held-out repos may come from an earlier model-assisted sweep,
  so they are not a neutral judge of what a lesson is.
- Whoever wrote the rule had seen a few of these skill descriptions in passing.
