# Can a search hook replace keeping lessons in the list?

No, not in this test.

The idea was to hide one-off lessons from the skill list and have a hook bring back the matching
ones when needed. The hook was replayed over past sessions on one person's catalog of about 900
skills.

| How lessons were matched | Right lesson in the top 5 | How often it fired | Firings that were right |
|---|---|---|---|
| Keywords (BM25), no threshold | about 51% (averaged per lesson) | about 99.6% of turns | about 0.1 to 0.3% |
| Keywords plus a stricter rule (5 kinds tried) | fell as firing fell | | 0.31% at most |
| Meaning (a static embedding model), user prompts, threshold 0.30 | about 23% | about 99% | about 0.2%; best seen about 0.4% |

The moments where a lesson was really needed were about 0.11% of all the moments the hook could
fire (105 of 93,176). A hook that fires almost every time is therefore almost all noise, and
making it stricter lost the right lessons faster than it cut the noise. The author removed the hook.

## What these numbers are worth

- They are the figures written down at the time. The raw outputs, the lesson index and the
  trap labels were never committed, so this repo cannot reproduce them.
- The top-5 figure counts only lessons that did fire in the past. Nobody knows how many were
  needed and missed.
- One small embedding model was tried. A larger one was not.
- One person's catalog. Yours may differ.

The scripts were removed in version 2.5.0. They can still be read at
[commit 84dc7a9](https://github.com/wan-huiyan/context-police/tree/84dc7a9/scripts/pilot).
If you added the pilot's `hook.py` to your `settings.json`, remove those entries: the file is no
longer installed.
