---
name: triage-work-items
description: Triage work items with a human in chat, so that proposed fields get confirmed. Use at the end of a session in which a ticket, backlog item or candidate came up, when charting a map ends, or when someone asks to triage the backlog. Not for moving GitHub issues through states.
---

# Triage work items

A human confirms, changes, drops or splits what an agent proposed about a **work item** (a ticket or
backlog item, one Markdown note each) or a **candidate** (a theme on a hub, `kind: candidate`). Triage
settles who may take an item, not who does: `assignee` stays empty. Someone already in mind is named in
the note's text.

Field meanings, allowed values and the checklist: [`docs/work-item-fields.md`](../../docs/work-item-fields.md).
Read it first. Of the proposed fields a candidate carries only `priority`.

**Reads:** the notes, and the backlog tables beside them. **Writes:** the frontmatter of the items the
human answered, new notes for split parts and confirmed rows, and the `## Triage order` section of a
backlog table.

Triage needs a human in the chat. An agent working alone leaves its items at `triaged: false` and says
in its report that they wait for triage.

## 1. Collect

An item **waits** when its `status` is `open` and `triaged` is not `true`. A missing `triaged` counts as
waiting. Re-read the notes now, even if you read them earlier in the session.

Pick the entry point:

- **End of a session:** every waiting item that came up in this session. After charting a map: all its
  new tickets. No limit. A backlog row added in this session counts too; older rows wait for a round.
- **Round:** at most 10 items from everything that waits, or from one project if the human named one.
  1. Search the whole root: the vault (the folder with `.obsidian/`) or repo that holds the work items.
     Ask if you can't tell which.
     `grep -rlE --include='*.md' '^kind: *(ticket|backlog|candidate)' <root>`, then read the frontmatter
     of each hit.
  2. Order by proposed `priority` (high, medium, low), then items with `agent` in `for`, then oldest
     `created`. Take the first 10.
  3. Fewer than 10? Fill the free places from the [old backlog rows](#old-backlog-rows).

Tickets of older maps without these fields join only when something touches them.

Fill in missing proposals before ordering. An item of size L gets the proposal **split**: work out the
parts, each with its own fields.

Done when every item you will show has a value in each proposed field and a reason you can state in one
line.

## 2. Show

One table per project, numbered straight through all of them:

| # | Item | Priority | For | Difficulty | Size | Decide with | Proposal | Why |
|---|---|---|---|---|---|---|---|---|
| 1 | Sitemap missing: crawlers find no list of pages | high | student, agent | easy | S | – | confirm | blocks the crawl fix; one route and a test |
| 2 | Split the database: data and users apart | medium | maintainer | hard | L | Jonas | split (2a, 2b) | two deployable steps |

- **Item** is the note's name plus what it is about, so the human can judge it without opening the note.
- **Proposal** is confirm, drop or split.
- **Why** covers the values. For an item that was confirmed before, it says what changed since.
- List the parts of a split under the table (2a, 2b, …) with their fields, and which part each item
  blocked by the original will wait for.

Below the tables, say how many more items wait, and how to answer: "ok" for everything as shown, or with
exceptions, such as "ok, 3 low, 5 drop, 7 skip". Then end your turn and wait for the answer.

## 3. Apply the answer

**An answer covers exactly the items it names, and "ok" covers exactly the items shown.** Everything else
is a skip. If the answer for one item is unclear or a question, settle that one in chat and apply the rest.

| Outcome | Write |
|---|---|
| confirm, with or without changes | the human's values, `triaged: true` |
| drop | `status: dropped`, `closed: <today>`, and a line in the note with the reason: the human's, else the one you showed |
| split | the note shrinks to the first part; each other part becomes a note of its own beside it. What the answer covered gets `triaged: true`. Items blocked by the original get the parts they need in `blocked_by` |
| skip | nothing; it comes back in the next round |

Right before writing, read the note again. If someone claimed, closed or triaged it in the meantime, leave
it and say so. After writing, run the checklist on each note you changed.

Done when every number shown has one of the four outcomes. Close with one line: how many were confirmed,
dropped, split and skipped, and how many still wait.

## Old backlog rows

A backlog table is a note with `type: backlog` whose open items are table rows. A row whose link leads to
a note with `kind: backlog` is already a work item; every other open row is an old row.

**Sort once.** The first time a round has free places, read all old rows of the table and sort them into a
section at the end of the same file:

```markdown
## Triage order

<!-- kept by triage-work-items; a row leaves this list once it is confirmed or dropped -->

### Probably done or outdated

- <the row's title, as in the table>: <why, in a few words>

### Worth doing first

### The rest
```

In later rounds, only add open rows that are missing from the list. Done when every old row is in the
list exactly once.

**Fill** free places from the top of the list down, across all tables (or the named project's). Before
proposing to drop a row, check what it claims against the code or page it names.

**After the answer:**

- **confirm:** now the row gets its note, beside the table, with `kind: backlog` and `origin` from the
  row. If the row has a detail note, that note gets the fields instead. Shorten the row to its title and a
  link to the note, and take it off the list. The fields live only in the note.
- **split:** the same for each part, with one row per part.
- **drop:** move the row to a `## Dropped` section of the table's file with the date and reason, and take
  it off the list. No note.
- **skip:** leave the row and the list as they are.

Write headings and rows in the language of the file.
