# Result: the hide command did not pass

Run on 2026-12-23 under [PROTOCOL.md](PROTOCOL.md). The rule and threshold were fixed on the
tuning set, and the held-out set was scored once. The rule was not changed afterwards.

**Reading it.** The command proposed fewer useful skills by mistake than the name-length rule
(5% of "keep" skills against 18%), but it found less than half of the lessons, and its score
was lower (0.75 against 0.86). So it is not part of the plugin. The third-party skills do not
separate the two rules: neither proposed any of them.

## Output
Tuning set F0.5 by rule threshold: 0: 0.45, 1: 0.55, 2: 0.55, 3: 0.52, 4: 0.00, 5: 0.00
Best baseline on the tuning set: 7+ words. Rule threshold in use: 2.

### Tuning set: 38 skills, 13 labelled hide, 25 keep

| rule | proposed | right | wrong | precision | recall | F0.5 | keep skills wrongly proposed |
|---|---|---|---|---|---|---|---|
| propose_hides.py | 15 | 8 | 7 | 0.53 | 0.62 | 0.55 | 28% |
| name has 7+ words | 26 | 12 | 14 | 0.46 | 0.92 | 0.51 | 56% |

### Held-out, all: 156 skills, 100 labelled hide, 56 keep

| rule | proposed | right | wrong | precision | recall | F0.5 | keep skills wrongly proposed |
|---|---|---|---|---|---|---|---|
| propose_hides.py | 45 | 42 | 3 | 0.93 | 0.42 | 0.75 | 5% |
| name has 7+ words | 88 | 78 | 10 | 0.89 | 0.78 | 0.86 | 18% |

Pass rule on this set: not met

### Held-out, one author only: 123 skills, 100 labelled hide, 23 keep

| rule | proposed | right | wrong | precision | recall | F0.5 | keep skills wrongly proposed |
|---|---|---|---|---|---|---|---|
| propose_hides.py | 45 | 42 | 3 | 0.93 | 0.42 | 0.75 | 13% |
| name has 7+ words | 88 | 78 | 10 | 0.89 | 0.78 | 0.86 | 43% |

Pass rule on this set: not met

### Third-party skills only (all keep): 33 skills, 0 labelled hide, 33 keep

| rule | proposed | right | wrong | precision | recall | F0.5 | keep skills wrongly proposed |
|---|---|---|---|---|---|---|---|
| propose_hides.py | 0 | 0 | 0 | 0.00 | 0.00 | 0.00 | 0% |
| name has 7+ words | 0 | 0 | 0 | 0.00 | 0.00 | 0.00 | 0% |

**Result: NOT PASSED**

## Inputs
- Tuning: `wan-huiyan/overnight-workflows` at 746624b
- Held-out, labelled by their author: `wan-huiyan/agent-traffic-control` at 3a0bddfa
- Held-out, all "keep": superpowers 7.0.2, skill-creator (f8c3f7d73a85), frontend-design 1.1.1,
  understand-anything 2.9.6, hallmark 2.0.0, humanizer 3.1.0, diagram-design 2.6.21,
  unslop (7b01aa91a3f0), eli5 1.0.0, schliff 8.11.1, i-have-adhd 0.3.0

To run it again, check those versions out into folders and run:

```bash
python3 proof/eval.py --tune <overnight-workflows> --held-out <agent-traffic-control> \
  --keep-only <folder of third-party plugins>
```
