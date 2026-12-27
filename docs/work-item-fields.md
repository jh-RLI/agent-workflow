# Work item fields

A **work item** is a ticket (a step on a wayfinder map) or a backlog item (work that fell out of
scope of an effort and waits to be picked up). Both are one Markdown note each and carry the same
YAML frontmatter. Every skill in this plugin that creates, claims or closes a work item uses these
fields and checks them (see [Checklist](#checklist)).

## Fields

```yaml
kind: ticket                 # ticket | backlog
project: oeplatform          # repo name; work without a repo uses a slug from the owner's slug list
map: "[[Map - X]]"           # tickets only: the map the ticket belongs to
origin: "access-log review, 2026-09-01"  # backlog only: where and when it surfaced
type: grilling               # research | prototype | grilling | task (tickets; optional for backlog)
mode: HITL                   # AFK (agent alone) | HITL (human in the loop)
status: open                 # open | claimed | done | dropped
assignee: null               # GitHub handle, else first name, or `agent`; empty while unclaimed
for: [student, agent]        # who may take it: maintainer | student | colleague | agent
priority: medium             # high | medium | low, within the project
difficulty: easy             # easy | medium | hard: skill and context needed, not effort
size: S                      # S (≤ ½ day) | M (≤ 2 days) | L (more: split before assigning)
decide_with: [Jonas]         # people the assignee must decide with; empty list if none
needs_you: null              # one-line question that stopped an agent; empty = nothing to answer
triaged: false               # true once a human confirmed for/priority/difficulty/size/decide_with
blocked_by: []               # ids of work items that must be done first
created: 2026-12-21
closed: null                 # date the status became done or dropped
```

Meaning of the less obvious ones:

- **status.** `claimed` + `assignee` is the claim: set both before starting work, so others skip
  the item. `dropped` means out of scope or won't do; it is never counted as done.
- **for.** `maintainer` is the person who leads the project and its maps; `student` and
  `colleague` take handed-off work; `agent` runs alone.
- **difficulty vs size.** Difficulty is how hard (filters what a student can take), size is how
  long (what a workload overview sums: S = 0.5, M = 2, L = 5 days). Keep both; "small but tricky"
  and "big but simple" are both real.
- **priority.** Ranks within one project only. High: hurts users now, or blocks other work. Medium:
  clearly worth doing, nothing breaks without it. Low: nice to have.
- **decide_with.** When set, the note has a section `## Decide with <name>` listing each decision
  the assignee must not take alone. HITL is different: it means a human works *in* the loop, not
  that someone must sign off on specific decisions.
- **needs_you.** Set by an agent that stops on something only a human can answer; the note then has a
  section `## Needs you` with the options and the agent's recommendation. Agents never start an item
  while it is set. Whoever records the human's answer clears it. Not the same as `blocked_by`, which
  waits for another work item.

## Who fills what

- **Mechanical fields** are always set by the agent, never left to a human: `kind`, `project`,
  `map`, `origin`, `status`, `assignee`, `created`, `closed`, `needs_you`.
- **Judgment fields** (`for`, `priority`, `difficulty`, `size`, `decide_with`) are filled by the
  agent as a proposal with `triaged: false`.
- **`triaged: true`** is set by the project's maintainer, or by an agent after the maintainer's explicit
  answer for that item. A blanket "ok" covers exactly the items shown. Agents working alone never set it.
  How to ask for that answer: [`triage-work-items`](../skills/triage-work-items/SKILL.md).
- **Changing a confirmed value:** an agent writes the new proposal and the reason in the note and sets
  `triaged: false`. It never changes a confirmed value silently.
- Closed items need no triage: `triaged: false` on a `done` or `dropped` item means nothing.

## Candidates

A **candidate** is a theme on a roadmap that may become its own map. It is not a work item and carries
fewer fields: `kind: candidate`, `project`, `status`, `priority`, `triaged`, `blocked_by`, `created`,
`closed`. Its only judgment field is `priority`. The checklist covers these fields only.

## Checklist

Run this on every work item a skill creates or touches. Repair what you can; report what you
cannot (e.g. an unknown project slug) instead of guessing.

1. All fields above are present (`map` only on tickets, `origin` only on backlog items).
2. Every value is one of the allowed values; dates are `YYYY-MM-DD`.
3. `status: claimed` has an `assignee`; `status: open` has none.
4. `status: done | dropped` has `closed`; `open | claimed` has `closed: null`.
5. `decide_with` not empty → the `## Decide with …` section exists.
6. `needs_you` set → the `## Needs you` section exists.
7. `size: L` and unclaimed → propose a split before anyone takes it.
8. Old items (fields like `owner`, `claimed`, `labels`, or `status: resolved`, or a backlog row
   without its own note) are converted when touched: `claimed` → `assignee`, `resolved` → `done`,
   drop `owner` and ticket `labels`, give the backlog row its own note (in triage: only once it is
   confirmed). No bulk migration.
