<h1 align="center"><img src="docs/readme/banner.svg" width="100%" alt="context-police"/></h1>

<p align="center">
  <img src="docs/readme/how-it-works.svg" width="720" alt="A small film. A robot, Claude, faces a cart piled with eight skills: order-tests, bagpipe-tuning, tide-tables, release-notes, cheese-curves, router-upgrade, beehive-log and kite-winds. A bar shows 925 skills, about 248 thousand tokens, far over a budget of 1 percent, and the robot gets dizzy. A police car arrives with its lights on and a shiba in a police cap says: Pull over! It keeps three skills for a bakery app and moves the other five off the list, still on disk. Last, a report lists each skill as on or off, with the reason."/>
  <br/><sub>A drawn story. The 925 skills are <a href="#-what-it-is">one real setup</a>, counted with every description in full; Claude Code trims the list to its budget by itself. The bakery is made up.</sub>
</p>

<p align="center">
  <a href="https://github.com/wan-huiyan/context-police/releases"><img src="https://img.shields.io/github/v/release/wan-huiyan/context-police" alt="GitHub release"/></a>
  <a href="LICENSE"><img src="https://img.shields.io/github/license/wan-huiyan/context-police" alt="license"/></a>
  <a href="https://github.com/wan-huiyan/context-police/commits"><img src="https://img.shields.io/github/last-commit/wan-huiyan/context-police" alt="last commit"/></a>
  <a href="https://www.python.org/"><img src="https://img.shields.io/badge/python-3.8+-yellow" alt="Python 3.8 or newer"/></a>
  <a href="https://claude.com/claude-code"><img src="https://img.shields.io/badge/Claude_Code-skill-orange" alt="Claude Code skill"/></a>
</p>

> **Got hundreds of Claude Code skills? Decide which ones belong in the always-loaded list, hide the rest without deleting anything, and see what it
> saved.** Claude Code now has the levers for this built in; the skill is the method for using them well.

**Start here:** [is it a one-off lesson or a real skill?](docs/lesson-or-skill.md) One page with the questions to ask, examples, and what to do with each.

## 🪙 What it is

Claude Code injects the **whole catalog of installed skills + agents into context on every turn** — and into **every subagent** you spin up. That's fine with a handful of skills. But if you run a [claudeception](https://github.com/anthropics/claude-code)-style learning loop that mints ~1 new skill per session, your `~/.claude/skills/` quietly balloons to **800+** entries... and *every single one* is force-loaded, forever, paid again on every fan-out.

The bill (measured on a real ~925-skill catalog): **~248k tokens** of skill descriptions per full injection — **~24× over a 1% context budget**. As of **v2.1.105** (2026-04-13; verify against your install with `/doctor`) Claude Code *enforces* that 1% budget natively (`skillListingBudgetFraction`): it collapses the least-used descriptions to bare names rather than pay the full bill, so ~248k is the *opt-in ceiling*, not the silent default (see ["Claude Code now does part of this natively"](#-claude-code-now-does-part-of-this-natively-as-of-v21105) below). It's still re-read every turn and multiplied across concurrent subagents, and small-context agent types (like `claude-code-guide`) can even overflow on launch with *"Prompt is too long" at 0 tokens.*

**context-police is the audit & curation toolkit for it.** The trimming levers themselves (`skillOverrides`, `disable-model-invocation`, the listing budget) are now native Claude Code features — the durable value here is deciding **what** to trim (episodic lessons vs real skills), applying it safely, and measuring the outcome:

1. 📏 **Measure** the real per-turn / per-subagent cost (from the cached-prefix token floor).
2. ✂️ **Trim** it — per-project with the verified `skillOverrides` lever, or globally with `disable-model-invocation: true` — **without deleting a single skill** (everything stays on disk + `/name`-invocable).
3. 📊 **Report** it — emit a self-contained, clickable **HTML recap** of exactly what got hidden and why.
4. 🧠 **Fix the root cause** — recognize that most of the bloat is *episodic lessons mis-stored as force-loaded skills*, then **curate them out of the always-on catalog** with `disable-model-invocation` (triaged by *description intent*, not name shape). A tempting alternative — surfacing the hidden lessons via an on-demand **retrieval hook** instead of force-loading — was tested to ground and **killed** (a base-rate wall: precision-when-firing was at most 0.31% with keywords and about 0.4% at best with embeddings; [the figures](docs/retrieval-test.md)). The curation flip pays regardless; the hook does not.

It's **allow-by-default** the whole way down: a skill is only ever hidden when it's clearly irrelevant to your current work, and every move is reversible.

## 🆕 Claude Code now does part of this natively (as of v2.1.105)

Good news, not bad: **Claude Code shipped a native version of this skill's core thesis** — in **v2.1.105 (released 2026-04-13)**. Version and defaults below are as of that release — **verify against your install with `/doctor`** (its **Skills** check shows the live values). Two settings do the work:

| Setting | Default (as of v2.1.105) | What it does |
|---|---|---|
| `skillListingBudgetFraction` | `0.01` (1%) | Caps the catalog at ~1% of the context window. When it's over budget, the **least-used** skills' descriptions collapse to bare names — still `/name`- and model-invocable, Claude just can't see *why* to reach for them. |
| `skillListingMaxDescChars` | `1536` | Per-skill cap on `description` + `whenToUse` (joined with `" - "`); anything longer is truncated **mid-word**, silently killing any trigger phrase past the cut. This is `/doctor`'s *"N descriptions exceed the per-entry cap"* line — gate it at publish time with [`check_skill_descriptions.py`](#-the-description-cap-gate). |

So `/doctor` now tells you something like *"563 skill descriptions will be dropped (10.8%/1% of context)… opting in would cost ~111k tokens every session."* Read it right:

- **That warning is the budget protecting you — it's context-police running automatically.** The ~111k is the bill you'd pay *if you opted in* to full descriptions; the 1% default silently absorbs it.
- **⚠️ Do NOT "fix" the warning by raising `skillListingBudgetFraction`.** That's the anti-pattern — it pays the ~111k every turn and burns rate limits faster. (That figure is in the **same ballpark** as this skill's earlier ~122k full-description estimate — measured on the current, already-trimmed catalog, so consistent rather than an exact match.)
- **The aligned fix is the opposite: shrink the catalog so the budget drops *irrelevant* skills, not useful ones** — exactly what this skill's `disable-model-invocation` sweep + per-project `"off"` do. `/doctor`'s drop-count is what *remains after* those levers fire.

The native budget makes context-police **more** useful, not less: `/doctor` is now the canonical readout for the cost this skill was built to measure, and the skill tells you which lever actually helps versus the one that backfires.

## 🌐 Works across harnesses (the problem is portable, the levers differ)

The catalog-bloat **problem** and the curation **methodology** aren't Claude-specific — the [Agent Skills open standard](https://agentskills.io) (`SKILL.md`) is shared by Claude Code, Cursor, Codex, Copilot CLI, and Gemini CLI. The always-on *listing* of skill names+descriptions scales with N on all of them; what differs is whether the harness has a **native budget** to bound it (researched 2026-06-17):

| Harness | Native listing budget? | Per-skill disable (keep manually-invocable) | Sub-agent ×N? |
|---|---|---|---|
| **Claude Code** | ✅ `skillListingBudgetFraction` 1% + `skillListingMaxDescChars` 1536 (defaults as of v2.1.105 — `/doctor` shows yours) | `skillOverrides`, `disable-model-invocation` | yes |
| **Codex** | ✅ ~2% / 8 000-char cap (descriptions shorten, then omit-with-warning) | `allow_implicit_invocation:false` / `enabled=false` | yes |
| **Cursor 2.4** | ❌ none documented | **`disable-model-invocation: true`** + `paths` glob | unverified |
| **Copilot CLI** | ❌ none | `disable-model-invocation` / `user-invocable:false` + `/skills` | **no** (sub-agents inherit no skills) |
| **Gemini CLI** | ❌ none | `/skills disable` + `@`-invoke | unverified |

**So:** on Claude Code and Codex the budget bounds the cost automatically; on **Cursor, Copilot CLI, and Gemini CLI there's no documented budget — context-police's manual curation is still the live answer.** And `disable-model-invocation` is part of the standard, so it works **verbatim on Cursor and Copilot CLI**, not only Claude Code. See the skill's *"Porting to another harness"* section for the recipe.

<img src="docs/readme/patrol.svg" width="100%" alt=""/>

## 🕹️ Quick Start

Just describe the symptom and Claude reaches for the skill:

```
You: my subagents are dying with "Prompt is too long" and I have like 800 skills installed.

Claude: [reads context-police] That's the force-loaded catalog. Let me first probe whether it's a
        universal overflow or just one small-context agent type, then I'll measure the cost and draft
        a per-project skillOverrides denylist (allow-by-default, fully reversible) you can review.

You: do it for this project.

Claude: [picks domain-irrelevant skills — bio DBs, cloud one-offs, single-incident traps that can
        never match this stack — sets them "off" in .claude/settings.json, protects your real stack,
        then renders an interactive HTML recap of every decision] Restart CC and the catalog shrinks.
```

The lever is a plain map in your **project's** `.claude/settings.json`:

```jsonc
{
  "skillOverrides": {
    "alphafold-database": "off",      // bio DB — irrelevant to a web app
    "scanpy": "off",                  // single-cell genomics — irrelevant
    "some-one-off-flask-trap": "off", // single-incident lesson, not a reusable skill
    "react-router-v7-migration": "on" // PROTECT: this is your real stack
  }
}
```

`"off"` drops the skill from the model-invocable catalog (reclaims its tokens) — the `SKILL.md` is untouched and still `/name`-invocable. Set it back to `"on"` (or delete the entry) to undo. **Takes effect on the next Claude Code restart.**

## 📦 Installation

**Git clone (always works):**

```bash
git clone https://github.com/wan-huiyan/context-police.git ~/.claude/skills/context-police
```

**Claude Code plugin (marketplace):**

Run the two commands one at a time:

```
/plugin marketplace add wan-huiyan/context-police
```

```
/plugin install context-police@wan-huiyan-context-police
```

Either way, restart Claude Code so the skill is picked up.

<img src="docs/readme/patrol.svg" width="100%" alt=""/>

## ✨ Without vs With

| | 🙀 Without context-police | 😺 With context-police |
|---|---|---|
| **Catalog cost** | CC's 1% budget silently collapses ~half your descriptions to bare names — you don't see which, or what the ~100k+/turn opt-in bill is | Measured via `/doctor` + the cached-prefix floor; catalog trimmed ~48% per-project so the budget drops *irrelevant* skills, not useful ones; the `×N` fan-out multiplier made explicit |
| **Small subagents** | `claude-code-guide` overflows: *"Prompt is too long" at 0 tokens* | Probe → it's *that agent type's* window, not a universal break; trim the noise |
| **Cutting noise** | Delete skills (lossy, irreversible) or `enabledPlugins` per-project (footgun — replace-semantics nukes everything you didn't relist) | `skillOverrides` per-project (scoped, reversible) — nothing deleted, all still `/name`-invocable |
| **Knowing what changed** | A diff of a settings file nobody reads | A clickable, searchable **HTML recap** of every skill by decision + reviewer reason |
| **The real problem** | Catalog keeps growing ~1 skill/session, forever | Recognized: most bloat is *lessons*, not *skills* → curate them out of the catalog by description intent (a retrieval-hook replacement was tested and killed) |

The "Without" column isn't a strawman — `enabledPlugins` per-project and bulk-deleting really are the obvious-but-wrong moves; this skill documents *why* and what to do instead.

## 🛠️ What you get

- **The verified levers, with the gotchas spelled out:**
  - `skillOverrides` (per-project, in `.claude/settings.json`) — the right tool for scoping noise to one project. **Not** `enabledPlugins` per-project (settings precedence: project *replaces* user, so it would disable every plugin you didn't relist).
  - `disable-model-invocation: true` (SKILL.md frontmatter) — the verified **global** lever: drops a skill's *name* from the catalog (reclaims the full per-skill cost) while keeping it `/name`-invocable + `rg`-reachable.
  - Two corrections to the naive plan: `"name-only"` only reclaims tokens for a skill the native budget is *still showing with a description* (a most-used one) — the least-used tail is already collapsed to bare names, so for them it's a **no-op**; only `"off"` reclaims the *name*. And `find-skills`/`search-skill` search **external** marketplaces only — they do **not** re-surface your hidden local skills.
- **A safe wide-denylist method** (the conservative cut → ~48%): anchored `startswith` matching (never substring — `"ml-"` would eat `html-...`), an explicit PROTECT allowlist for your real stack, a review-panel vetting that keeps **ON** anything *any* reviewer flags (union, not intersection — because a wrongly-hidden relevant skill is the only harm).
- **A description-cap check** (`scripts/check_skill_descriptions.py`). See below.
- **An interactive HTML recap** (`scripts/render_treatment_report.py`) — arcade-styled, self-contained, opens from `file://`, with clickable tiles → a searchable explorer of every skill by decision (off / on / kept / added / override + reason).
- **The durable root-cause analysis** — why the bloat is a knowledge base in the wrong substrate, the *two distinct strategies* that follow (curation vs retrieval-hook-replacement), and the measured reason only one of them works.

## 🚧 The description-cap gate

`scripts/check_skill_descriptions.py` fails when a skill description is over the length cap and, with
`--triggers`, lists the trigger phrases that get cut off.
[publish-skill has the same check](https://github.com/wan-huiyan/publish-skill/blob/main/plugins/publish-skill/scripts/check_skill_descriptions.py)
and runs it when you publish a skill. The steps for trimming a long description safely are in
[SKILL.md](SKILL.md).
How often descriptions are cut in popular public skill repos: [measured in publish-skill](https://github.com/wan-huiyan/publish-skill/blob/main/docs/proof/listing-limit.md).

The script is still here if you call it from CI:

```yaml
- run: python3 scripts/check_skill_descriptions.py . --no-color
```

Exit `0` clean · `1` over cap or broken by line-wrap · `2` bad path.

## 📊 The interactive recap

<p align="center">
  <img src="docs/readme/recap.gif" width="760" alt="The report the skill makes, for a made-up bakery app: 25 skills, 15 turned off, 10 kept on. A click on Turned off lists them by name. A click on Added off shows two with the reason, such as: one incident, fixed in March, a note, not a skill. A click on Pulled back on shows two that reviewers kept."/>
  <br/><sub>The report it makes: what was hidden, what stayed, and why. The app and its 25 skills are made up.</sub>
</p>


After you apply a treatment, render a clickable HTML report of exactly what happened:

```bash
# Resolve across all three install roots. A plugin install creates neither of the first two.
S="${CLAUDE_PLUGIN_ROOT:+${CLAUDE_PLUGIN_ROOT}/skills/context-police/scripts/render_treatment_report.py}"
[ -f "$S" ] || S="$HOME/.claude/skills/context-police/scripts/render_treatment_report.py"
[ -f "$S" ] || S="$(find -L "$HOME/.claude/plugins/cache" -mindepth 7 -maxdepth 7 \
    -path '*/context-police/*/skills/context-police/scripts/render_treatment_report.py' 2>/dev/null \
  | awk -F/ '{print $(NF-4)"\t"$0}' | sort -V -k1,1 | tail -1 | cut -f2-)"

if [ -f "$S" ]; then
  python3 "$S" \
    --settings .claude/settings.json \
    --skills-dir ~/.claude/skills \
    --decisions panel-decisions.json \
    --title "My Project" \
    --out skill-treatment.html
else
  echo "render_treatment_report.py: not found - tried \$CLAUDE_PLUGIN_ROOT/skills/context-police/scripts/, ~/.claude/skills/context-police/scripts/, and the plugin cache"
fi
```

> **Why the resolver?** A `/plugin install` puts the script under `~/.claude/plugins/cache/<marketplace>/context-police/<version>/skills/context-police/scripts/` — `~/.claude/skills/context-police/` never exists, so a single hardcoded root silently misses and the recap step does nothing while the summary still reads clean. The version is ranked on its own path segment (`$(NF-4)`), not the whole path, because the marketplace name comes first and would otherwise decide the ordering.

- Data-driven & honest-by-construction: it reads the OFF set straight from your `settings.json`, enumerates the skills universe, and computes the bare-name token estimate (`Σ(len(name)+3)/4`, paid every turn + per subagent).
- The `--decisions` file is optional (`{"pulls":[…],"adds":[…],"override":[…]}`); omit it for a plain off/on drill-down, pass it to surface the review-panel reasons.
- All data is inlined — no server, no build. On macOS, `open skill-treatment.html`.

**Optional JSON receipt for hooks/CI/agents:** add `--json-out skill-treatment.json` to the command above.

The JSON receipt mirrors the HTML recap with `schema_version`, token estimates, off/on counts, decision lists, and privacy flags. That gives automation a stable artifact to attach to CI logs or agent handoffs without scraping the HTML report.

<img src="docs/readme/patrol.svg" width="100%" alt=""/>

## 🧠 The durable fix (two strategies — keep them separate)

`skillOverrides` is a per-project **symptom** fix. The real growth driver is that the mint loop adds ~1 skill/session and force-loads them all forever — and **most of those are episodic lessons** (single-incident gotchas like `flask-flash-silently-dropped-without-base-render`). Those aren't skills; they're **lessons**, and lessons belong in a *searchable archive surfaced on demand* — not the always-loaded catalog. Two strategies follow from that, and conflating them is the trap:

**1. Curation — the real, measured win (and it's now executed).** Flip the episodic *traps* to `disable-model-invocation: true`: they leave the always-on catalog (reclaiming tokens) while staying `/name`-invocable and `rg`-reachable. This pays *regardless of any retrieval mechanism*. The one prerequisite is **a correct trap/procedure classifier — by description *intent*, not name shape.** A hyphen-count heuristic mislabeled **171/886 skills**: name-invoked *procedures* (`auto-review-loop`, a feature-evaluator) that would be wrongly hidden, and genuine reactive *traps* kept force-loaded forever because of name markers like `worktree`/`handoff`. The discriminator: *does the agent go looking for it by name (procedure → keep) or does it only help if surfaced reactively to warn of a mistake (trap → curation candidate)?* On a real ~886-skill catalog this curated to 434 traps / 452 procedures, and **404 traps were flipped** — after a *blind second-rater + 2-of-3 majority tie-break* rescued **33** mislabeled procedures from the hide-list (the dangerous direction is a useful playbook mislabeled as a trap).

**2. Retrieval-hook-as-replacement — tested to ground, killed.** The appealing alternative was a **two-trigger retrieval hook** (`UserPromptSubmit` + `PostToolUse`) that indexes the `SKILL.md` corpus in place and injects only the top-K relevant traps as `additionalContext` — letting you hide traps *"safely"* because the hook would surface them when needed. **It can't.** A keyword score floor fires on **~99.6% of all turns** at any threshold, and every specificity gate (distinctive-token count, IDF-sum, score margin, distinctive-coverage) fails the same way. The load-bearing reason is a **base-rate wall**: genuine-trap moments are **~0.1% of all triggers**, so even a *perfect* gate would fire ≤0.1% of the time — making precision-when-firing **0.31% at most, ~99.7% noise** at the strictest setting. **Embeddings — the one untested precision lever — were then tested and fail identically** (semantic cosine over `user_prompt`: ~23% recall at ~99% firing; best realized precision ≈0.4%). It's arithmetic, not embedder quality. ([Figures and their limits](docs/retrieval-test.md).) So the shadow hook was **removed**, and the lever is curation (Strategy 1) plus the agent's own *grep-lessons-on-task-start* discipline.

Don't sell *"the hook makes it safe to hide traps"* — that claim is false. Hiding traps is a curation cost/benefit call decided on **catalog-cost** grounds, not a recall gain.

<img src="docs/readme/patrol.svg" width="100%" alt=""/>

## ⚖️ Limitations & honesty

This skill leans **cautious**, on purpose. The honest caveats:

- **Allow-by-default → the only failure mode is a wrongly-hidden *relevant* skill.** A missed cut is just unrealized savings (harmless); an over-eager cut hides something you wanted. That asymmetry is why the wide-denylist method uses a PROTECT allowlist and a union-not-intersection review panel. It still isn't zero-risk — review the OFF set.
- **The global `disable-model-invocation` lever rests on an *unmeasured* premise.** Hiding a skill's name assumes bare-name auto-recall is *already marginal at scale* — that's docs-derived reasoning, **not** a measured counterfactual (every transcript ever recorded had force-load ON). Treat the global mass-hide as a tradeoff (measured *benefit*: ~4.9k bare-name → ~122k full-desc tokens/injection — in the same ballpark as `/doctor`'s reported ~111k to opt back into full descriptions (measured on the current, already-trimmed catalog) — every turn × every subagent × every project; unmeasured *cost*: passive name-recognition), not a slam dunk. The flip is a cost/benefit call **you** own.
- **The retrieval-hook replacement was tested and KILLED — don't expect it to make hiding "safe".** A keyword score floor fires on **~99.6% of all turns**, and every specificity gate (distinctive-token count, IDF-sum, score margin, coverage) hits the same **base-rate wall**: genuine-trap moments are ~0.1% of triggers, so precision-when-firing is **0.31% at most**. **Embeddings fail identically** (~23% recall at ~99% firing). It's arithmetic, not a tuning gap — so the shadow hook was removed and curation is the only lever. Two real prerequisites *do* gate curation: fix the classifier **by description intent** (a hyphen-count heuristic mislabeled 171/886 skills), and **independently re-rate a single-rater hide-list before any destructive sweep** (a blind second-rater + tie-break rescued 33 procedures wrongly marked as traps).
- **Don't blow away an existing relevance-curated `skillOverrides` when you add the global flip.** They hide *different* things: the global flag hides *traps everywhere* (keeps `/name`); a per-project `skillOverrides` "off" map is usually a *relevance* hide (bio/research skills irrelevant to this repo) that intent labels can't reconstruct. Surgical merge: `new_off = old_off − (globally-flipped traps) − (rescued procedures)`.
- **`"name-only"` is a no-op for any standalone skill the native budget has *already* collapsed to a bare name** (the least-used tail) — it only reclaims tokens for the most-used skills still showing a description; and `find-skills`/`search-skill` won't resurface your hidden local skills. Don't rely on either as a safety net.
- **It can't read minds about *your* stack.** The denylist is a draft for *you* to review, not an auto-apply.
- **Takes effect on restart** — the catalog is injected at session start.
- **No command picks the lessons for you.** We tried one that scores each name and description. It wrongly
  proposed fewer useful skills than a name-length rule (5% against 18%) but found less than half of the
  lessons, and scored lower overall (0.75 against 0.86). It is not part of the plugin:
  [the test and its result](archive/hide-command-test/RESULTS.md).

No overclaiming: the symptom fix (`skillOverrides`) is solid and reversible; the root-cause fix is **curation** (now measured *and* executed — 404 traps flipped), and the retrieval-hook idea that once looked like the answer is honestly reported as tested-and-dead.

## 🔧 Dependencies

| Dependency | Required? | Without it |
|---|---|---|
| Claude Code | ✅ required | n/a — this is a CC skill |
| `python3` (3.8+) | optional | the levers + method still work by hand; you just can't render the HTML recap |
| `rg` / standard CLI | optional | used for verifying a hidden skill is still reachable |

No third-party Python packages — the recap script is stdlib-only.

### 🔁 Maintaining the plugin copy

The skill ships twice: the repo root (`SKILL.md` + `scripts/`) is the **source of truth**, and `plugins/context-police/skills/context-police/` is a byte-identical copy for the plugin marketplace. Don't edit the plugin copy directly — edit the root, then sync:

```bash
scripts/dev/sync_plugin_copy.sh          # copy root SKILL.md + scripts/ into the plugin
scripts/dev/sync_plugin_copy.sh --check  # verify only; exits non-zero on drift
```

CI (`npm test`, zero-dependency `node --test`) fails if the copies drift or the manifests disagree. `scripts/dev/` is dev tooling and is excluded from the plugin copy.

<details>
<summary><b>✅ Quality checklist — what this skill guarantees</b></summary>

- Every lever is **verified** against `code.claude.com/docs` (the settings-precedence + `disable-model-invocation` behavior was empirically confirmed, not assumed).
- The denylist method is **allow-by-default and reversible** — nothing is deleted; entries flip back to `"on"`.
- The HTML recap is **honest-by-construction** — numbers are computed from your actual `settings.json` + skills dir, not hand-entered.
- The root-cause curation is gated on a **fixed-by-intent classifier** + an **independent re-rate of the hide-list** — the skill asks for both before any destructive sweep.
- Tradeoffs (unmeasured global-hide premise, the tested-and-killed retrieval hook) are stated up front, not buried.
</details>

<img src="docs/readme/patrol.svg" width="100%" alt=""/>

## 🧰 Related tools

- **[token-torch](https://github.com/wan-huiyan/token-torch)** — shows what each merged pull request cost, worked out from your session logs.
- **[memory-hygiene](https://github.com/wan-huiyan/memory-hygiene)** — the right **substrate for the episodic lessons** this tool evicts from the always-on catalog.
- **[claude-ecosystem-hygiene](https://github.com/wan-huiyan/claude-ecosystem-hygiene)** — the **bundle** that distributes context-police alongside its sibling hygiene tools.

## 🤝 Related skills

- **`concurrent-session-curating-shared-global-dir`** — the shared `~/.claude/skills/` dir grows *live* across parallel sessions.
- **`claude-code-subagent-agenttype-overrides-session-model`** — a different subagent-context gotcha (a workflow `agentType` silently pins a cheap model).
- **[claudeception](https://claude.com/claude-code)** — the skill-minting loop that *causes* the bloat in the first place (this skill is its cleanup crew).

## 📜 History

See [CHANGELOG.md](CHANGELOG.md).

## 📄 License

[MIT](LICENSE) © Huiyan Wan

<p align="center">
  <img src="docs/context-police-banner.svg" width="420" alt="The first context-police banner, in pixel art: a patrol car with a siren under a night sky"/>
  <br/><sub>Built with 🪙 and a tiny pixel siren. Meow meow ~^.^~</sub>
</p>
