# Stage: tickets

**Starts when** the block says `Stage: tickets` and the spec exists. If the block already says `Gate 1:
approved`, an earlier session stopped after the gate: go on with the first of steps 3 to 6 that isn't done
(`git log`, the `**Issue:**` lines and the issue bodies show it).
**Reads** `.scratch/<slug>/spec.md`, `docs/agents/issue-tracker.md`, the repo lines.
**Writes** `.scratch/<slug>/issues/NN-<ticket>.md`, one file per ticket; after Gate 1 a commit and the
issues. These tickets are not work items: no frontmatter, the fields below are all they carry.
**Ends when** Gate 1 is approved and steps 3 to 6 are done, or ruled out by the repo lines, the tracker or
the human.

## Steps

1. **Draft the tickets** as files, before the human sees the breakdown. Follow `to-tickets` up to
   its "Quiz the user" step, except:
   - write its local ticket files now, with `**Status:** draft`, and set `Tickets:` in the block;
   - missing tracker or labels: go on without `/setup-matt-pocock-skills`.

   *Built-in:* cut the spec into vertical slices: each one goes through every layer it needs, can be
   checked on its own and fits one agent session. Small work may be a single ticket. Number the files from
   `01`, blockers first. Each file holds a title, **What to build** (behaviour, no file paths), **Blocked
   by**, **Status: draft**, and acceptance criteria as checkboxes.

   Done when every decision, seam and user story in the spec is covered by a ticket. Docs impact gets no
   ticket: the docs stage carries it out.
2. **Gate 1.** Show the human, in one message:
   - the spec in three sentences, with its path, and its Docs impact table;
   - the tickets: title, blocked by, what each delivers; ask whether the cut and the blockers are right;
   - every repo file you drafted (`AGENTS.md` lines, tracker, docs layout, glossary, ADRs), with its path;
   - what happens after a yes: which issues are filed where (or handed over as text), the branch name,
     whether it is pushed.

   Then ask for approval, and stop until it comes. Up to this point everything exists only as uncommitted
   files in the worktree. What counts is a **human's explicit yes to this message**: a yes to the seams, or
   "run it through" said earlier, is not one. "Yes, but change X" is a yes if X leaves you nothing to
   decide: change it and go on. So is a yes that a human wrote into the note under `## Needs you`. Any other
   change → change the files, show what is different and ask again.

   On the yes, write `Gate 1: approved <date> by <human>` into the block at once.
3. **Commit**, so the approved files are safe. Set the tickets' status to `ready-for-agent`. Stage exactly the
   approved files: `.scratch/<slug>/` (`git add -f` if the repo ignores it) and the drafted repo files.
   Check `git status`, then commit in the repo's message style and following `AI attribution`.

   With `pipeline-files: local`: move the drafted `docs/agents/` files into `Repo`, where the next run finds
   them; add them and `.scratch/` to the file that `git rev-parse --git-path info/exclude` prints; commit
   only what is left (`AGENTS.md` lines, glossary, ADRs), if anything.
4. **Publish the issues**, as the tracker file and `Agent rights` allow:
   - *tracker is the `.scratch` files:* nothing to file.
   - *rights `none`:* write each issue's title and body, ready to paste, blockers first, under `## Needs you`
     in the run note, set `needs_you` to "File these issues and give me their numbers", and show the same text
     in the chat. The human files them; the stage stays `tickets` and the note stays claimed until the numbers
     are there. Then clear the field and the section. The human wants no issue → go on without numbers.
   - *`branches+issues` or more:* file them yourself.

   One issue for the spec, then one per ticket, blockers first so that each can name its blockers. A single
   ticket shares one issue with the spec. If the run note already names an issue for this work, that is
   the spec's issue: comment on it and leave its text alone. Labels only if the repo already uses them.

   As soon as you have a number, write it as `**Issue:** #42` into its file (a shared issue: into the spec and
   the ticket). A file that has one is already filed; when you continue a stopped run, also look for the title on
   the tracker before you file.

   Each body is a short version plus the path of its file. Spec: the problem, and the solution in two
   sentences. Ticket: what to build, the acceptance criteria, the blockers. A shared issue has both. With
   `pipeline-files: local` nobody else can open the file: the body carries the full text.
5. **Name the branch** by the repo's convention (`CONTRIBUTING.md`, `AGENTS.md`, existing branches), with the
   spec's issue number if the convention has one: `git branch -m <new name>` in the worktree. No convention →
   the slug stays; no number → leave it out.

   If step 3 made a commit, bring it up to date: the files with their issue numbers, and the subject if the
   convention wants a number there. Amend it while it is unpushed, else add a second commit.
6. **Push the branch**, if step 3 made a commit and the rights allow it. Then turn the path in the body of each
   issue you filed into a link, if its file is on the branch. Commit but no right to push → give the human the
   push command.

Then update `Branch:`, `Spec:`, `Tickets:` and `Stage: implement` in the block, and stop.
