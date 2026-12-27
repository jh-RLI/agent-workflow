---
name: pipeline
description: Pipeline run, spec → tickets → implement → docs → review, one stage at a time. Use when a map ticket or backlog item changes how the product behaves, or when a note with a "## Pipeline run" block should continue.
---

# Pipeline

A **run** carries one piece of work through spec → tickets → implement → docs → review. Humans decide at
two **gates**: Gate 1 ends the tickets stage, Gate 2 ends the review stage. Small work passes every
stage too, with smaller outputs.

**Input:** the path of the **run note**, a Markdown note for one map ticket or backlog item. Its
`## Pipeline run` block says where the run is. No path given → ask for it.
**Output:** the files of the current stage, and the updated block.

## Steps

1. **Read the run note** in full and run the checklist in
   [`docs/work-item-fields.md`](../../docs/work-item-fields.md) on it. Note `done` or
   `dropped` → say so and stop. If `needs_you` is set, take the human's answer from the note, else put the
   question to them first; then move the answer, with name and date, to `## Answers` in the note, clear the field and
   remove the section.
2. **No block yet → [open a run](#open-a-run).** Block there → the claim belongs to the run, whoever holds
   it: go on, and claim the note again if it is unclaimed.
3. **Do the stage named in the block.** Open only `stages/<stage>.md` and follow it to its end condition.
   No file for that stage → this version doesn't ship it yet: say so and stop.
4. **Update the block**, then report to the human: what was written, where, and which stage is next.
   After spec, go on with tickets in the same session. After any other stage, stop: the next stage
   starts in a fresh session with the same instruction, `pipeline <run note>`.

## Open a run

1. **Hand-off rule.** Work that **changes how the product behaves** gets a run. Everything else is a
   **plain task**, done directly in its ticket: a data run, a deploy, provisioning, a measurement, a config
   value, a bug fix under ~20 lines that comes with a test. A new feature gets a run, however small. Plain
   task → say so and stop.
2. Every item in the note's `blocked_by` is done, and nobody else has claimed the note; otherwise say what is
   in the way and stop.
3. **Ask the human** whether to open the run, naming the repo, the base branch and the **slug** (short,
   kebab-case) you would use. Continue after their yes to these values; ask also when the note says
   `mode: AFK` or the human said "run it through".
4. Claim the note: `status: claimed`, `assignee`: the human you work with, or `agent` if you run alone. It
   stays claimed until the run ends or [only a human can go on](#rules-for-every-stage).
5. Create the run's own worktree beside the repo, so the human's checkout stays as it is. The branch is
   named after the slug until Gate 1 gives it its final name. Without a remote, skip the fetch and start
   from `<base>`:

   ```sh
   git -C <repo> fetch origin
   git -C <repo> worktree add --no-track -b <slug> ../wt-<slug> origin/<base>
   ```

6. Append the block to the note with `Stage: spec`.

## The `## Pipeline run` block

```markdown
## Pipeline run

- Stage: implement
- Repo: /home/me/github/shop
- Worktree: /home/me/github/wt-csv-export
- Branch: feature-41-csv-export
- Base: main
- Spec: .scratch/csv-export/spec.md (#41)
- Tickets: .scratch/csv-export/issues/ (#42, #43)
- Gate 1: approved 2026-12-28 by jh-RLI
- Updated: 2026-12-28, issues filed, files committed
```

One `- Key: value` line per key, in this order; write `none` until there is a value. Set a value as soon as
it exists, and refresh `Updated` whenever you stop, also in the middle of a stage.

| Key | Value |
|---|---|
| Stage | the stage to do next: `spec`, `tickets`, `implement`, `docs`, `review`; then `gate 2` (waits for the human's merge) and `done` |
| Repo, Worktree | absolute paths: the human's checkout, the run's worktree |
| Branch, Base | the run's integration branch; the branch it starts from and merges into |
| Spec, Tickets | paths inside the worktree, issue numbers in brackets once filed |
| Gate 1 | `open`, or `approved <date> by <human>`; implement starts only on `approved` |
| Docs branch | only if docs go to a second repo: `<repo path> <branch>`, plus `waits for release` |
| Review | only from the review stage on: path of the review report |
| Updated | date, and in a few words the last thing that happened or what the run waits for |

An open question for a human is not in the block: it lives in the note's `needs_you` field.

## Rules for every stage

- **Matt Pocock's skills.** Where a stage names one, look for `<name>/SKILL.md` in `~/.claude/skills/`,
  `~/.agents/skills/` and the repo's `.claude/skills/` and `.agents/skills/`. Found → read the file and
  follow it as a checklist, with the exceptions the stage lists (most of them can't be called as a
  skill). Not found, or the human asked for the fallback → do the stage's built-in step. Leave the
  installed files unchanged.
- **Repo lines.** The repo's `AGENTS.md` (else `CLAUDE.md`) sets what agents may do there:

  | Line | Values | If missing |
  |---|---|---|
  | `Agent rights:` | `none`: publish nothing, hand the human paste-ready text and commands · `branches+issues`: also push branches, file and comment on issues · `branches+issues+PR`: also open PRs | `none` |
  | `AI attribution:` | `on` / `off`: AI trailers and footers in commits, issues and PRs | `off` if the repo has an `AI_COVENANT.md`, else your tool's default |
  | `pipeline-files:` | `commit`: `.scratch/<slug>/` is committed and the file is canonical · `local`: it stays out of git and the issue is canonical | `commit` |

  Merging is always a human's decision.
- **Untracked context.** A worktree holds tracked files only. A gitignored `CLAUDE.md`, glossary or
  `docs/agents/` file exists only in `Repo`: look there too.
- **Only a human can go on, and none is there** (you run alone, or they don't answer): set `needs_you`
  to the question in one line, add a `## Needs you` section with the options and your recommendation (at a
  gate: the full gate message), set the note back to `status: open` without assignee, and end. A
  gate is never passed on an assumption.
