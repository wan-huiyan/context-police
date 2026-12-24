# One-off lesson or real skill?

A **lesson** records one mistake so it is not made again. A **skill** is a way of doing a job
that you will use again. Both can be saved as a `SKILL.md`, and every one that stays in the list
costs context on every turn.

## Questions to ask

Read the description, not the name. Warning-shaped names are often lessons, but not always.

1. **Is it a command you type yourself?** Signs are `argument-hint` or `allowed-tools` in the
   frontmatter, or a heading that ends in "Command". If so, stop here: it is neither. See below.
2. **Would the agent go looking for it by name**, to do a job? Then it is a skill.
3. **Does it only help if it turns up by itself**, to warn about one specific mistake? Then it
   is a lesson.
4. **Still not sure?** Treat it as a skill. Hiding a skill you need goes unnoticed and costs
   you. Keeping one lesson too many costs a few tokens.

## Examples

All six are invented.

**One-off lessons**

| Name | Description | Why it is a lesson |
|---|---|---|
| `export-drops-leading-zeros` | Use when order numbers lose their leading zeros in a spreadsheet export. | One symptom, one fix. Nobody asks for it by name. |
| `nightly-job-runs-in-utc` | Use when the nightly job seems to run at the wrong hour. | A fact learned from one incident. |
| `update-the-lockfile-twice` | Use when the build still sees the old package after an upgrade. | The name reads like a task, but it only warns about one trap. |

**Real skills**

| Name | Description | Why it is a skill |
|---|---|---|
| `release-notes` | Write release notes from the merged pull requests. | A job you ask for, again and again. |
| `migration-review` | Check a database migration before it runs. | A procedure the agent reaches for each time there is a migration. |
| `never-guess-a-column` | Look up the table schema before writing any query. | The name reads like a warning, but it is a habit used on every query. |

## What to do with each

**Lesson: hide it, do not delete it.** Add this line to its frontmatter:

```yaml
disable-model-invocation: true
```

The file stays on disk. You can still call it with `/name` and find it by searching the files.
The agent will no longer pick it up by itself, so make searching your lessons a habit at the
start of a task.

**Skill: leave it on.** If it is a good skill that does not fit one project, turn it off for that
project only with `skillOverrides` in the project's `.claude/settings.json`. That setting does not
apply to plugin skills; manage those with `/plugin`.

**Command you type: the line above is already right for it.** It stops the agent from running the
command on its own while you keep `/name`. Do not remove the line because the skill looks
"wrongly hidden".

## Before you change many at once

- Have the list checked again by raters who do not see the first answers and who read the whole
  file. Hide a skill only when at least 2 of 3 agree.
- Do not expect a script to choose for you. We tried one and it
  [did not pass its test](../archive/hide-command-test/RESULTS.md).
- Do not count on a search hook to bring hidden lessons back. [It was tested](retrieval-test.md)
  and could not.
