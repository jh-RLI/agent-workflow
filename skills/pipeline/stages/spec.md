# Stage: spec

**Starts when** the block says `Stage: spec`.
**Reads** the run note; if it belongs to a map, the map and every decision ticket the note links; the
repo's glossary, ADRs, `AGENTS.md` and `docs/agents/`.
**Writes**, all in the worktree: `.scratch/<slug>/spec.md`, plus drafts of missing repo files, glossary terms
and ADRs. Nothing is
committed or published in this stage.
**Ends when** the human has confirmed the **seams** (the interfaces the feature is tested at) and the spec
is written with them.

## Steps

1. **Check the repo's files.** Any of these missing → draft it as described in
   [`../missing-repo-files.md`](../missing-repo-files.md): the three repo lines in `AGENTS.md`,
   `docs/agents/issue-tracker.md`, `docs/agents/docs.md`.
2. **Collect the decisions.** Read every linked ticket in full and look at the code the change touches.
   Note each decision the spec needs and nobody has made yet, with your recommendation. Done when every
   other decision has a source: a ticket, an ADR, or the run note.

   The spec is shared, while map, tickets and run note may be private notes. So the spec states each
   decision with its reason in full, and names as source what a reader of the repo can open, else who decided
   and when ("Jo, 2026-12-21"). The same holds for tickets and issues.

   A term the glossary lacks, or a decision that is hard to reverse and surprising without its reason, goes
   into the repo's glossary or ADR folder as a draft, if the repo has one (`domain-modeling` if installed).
3. **Ask the human once**, in one message: the open decisions from step 2, and the **seams** you propose
   (existing ones before new ones, as high as possible, ideally one). Wait for their answers.
4. **Write the spec.** Follow `to-spec`, except:
   - its publish step and label: publishing happens at Gate 1, in the tickets stage;
   - user stories: only those that differ in actor or behaviour, usually two to six;
   - its seam check: that was step 3;
   - missing tracker or labels: go on without `/setup-matt-pocock-skills`;
   - each decision names its reason and source, as in step 2;
   - add the section **Docs impact** (step 5) before Out of Scope.

   *Built-in:* write these sections, in the glossary's words and without file paths, which go stale
   (Docs impact is the exception): **Problem** and **Solution**, both from the user's view; **User stories**
   ("As a …, I want …, so that …"), two to six; **Decisions**, each with its reason and
   source; **Seams & Tests**: the confirmed seams, what is tested at each, similar tests in the repo; **Docs
   impact**; **Out of scope**.
5. **Docs impact** settles where the docs go; the docs stage only carries it out. Use the docs layout in
   `docs/agents/docs.md`. One row per doc kind:

   | Doc kind | Page | Extend / create |
   |---|---|---|
   | user | `docs/export.md` | extend: section "CSV" |
   | developer | none | interfaces unchanged |
   | operator | none | nothing to install or configure |
   | agent guidance | none | no new area an agent must read about first |
   | changelog | `CHANGELOG.md` | extend: always written |

   Open the candidate pages before you choose. Extend a page that covers the area; create one only where
   none does, say why, and include its navigation entry. The layout has no place for a kind → write that
   in the row, plan the content under a short heading "Using it" on the developer page, and propose a backlog item.
   Content for a place outside the repo and its docs repo (a wiki, a paper) becomes a line on the run
   note: the pipeline writes nothing there.

Then set `Spec:` and `Stage: tickets` in the block.
