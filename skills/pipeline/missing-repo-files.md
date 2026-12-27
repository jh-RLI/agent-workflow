# Missing repo files

Drafts for files the pipeline needs in a repo that doesn't have them yet. Write them in the run's
worktree; the human confirms them at Gate 1. An existing file
keeps its content, even if it differs from the template; only missing repo lines are added to it.

With `pipeline-files: local`, write the two `docs/agents/` files into `Repo` instead, so the next run finds
them, and add them and `.scratch/` to the file that `git rev-parse --git-path info/exclude` prints.

## Repo lines in `AGENTS.md`

```markdown
Agent rights: none
AI attribution: off
pipeline-files: commit
```

Propose what the repo already says in other words (e.g. in `CLAUDE.md` or `CONTRIBUTING.md`), else the value
from the "If missing" column in [`SKILL.md`](SKILL.md), and name the reason at Gate 1. With an
`AI_COVENANT.md` in the repo only `none` and `off` fit. Until the human has confirmed a line, its "If
missing" value applies. If the repo keeps its agent instructions out of git on purpose (a gitignored
`CLAUDE.md`), propose `pipeline-files: local` and add the lines to that file, after the yes at Gate 1.

## `docs/agents/issue-tracker.md`

```markdown
# Issue tracker

Issues live in <GitHub issues of <owner>/<repo> | the files below, no other tracker>.
Who may file them: see `Agent rights` in `AGENTS.md`.

- One folder per feature: `.scratch/<slug>/` with `spec.md` and one file per ticket in `issues/NN-<title>.md`.
- Drafts stay in these files. They are published after a human approved them (Gate 1 of the pipeline).
- Comments on a ticket go under `## Comments` at the end of its file.
```

The tracker the repo's own instructions name; else a GitHub or GitLab remote with issues in use; else the
files.

## `docs/agents/docs.md`

The **docs layout**: where each doc kind lives. Draft it from a scan of the repo (docs folder, site
config, README, changelog, install guide), with real paths only:

```markdown
# Docs layout

| Doc kind | Place |
|---|---|
| user | `docs/usage/<feature>.md` |
| developer | `docs/dev/<area>.md` |
| operator | none (open: no install guide yet) |
| changelog | `CHANGELOG.md`, section Unreleased |
| agent guidance | pointer lines in `AGENTS.md` |

Conventions: <navigation entry, file header, language>
Build check: `<command>`, or none
```

- A kind with two places gets a rule for choosing between them. A second repo that holds only docs may be
  named, with its path.
- A kind without a place gets `none (open: <why>)`; the place is the human's to choose.
- Unless `pipeline-files` is `local`, add a pointer to `AGENTS.md`: "Before writing docs, read
  `docs/agents/docs.md`."
