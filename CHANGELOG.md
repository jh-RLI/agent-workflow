# Changelog

Every change adds a line under "Unreleased", written for the people who use the plugin.

## Unreleased

- New skill `pipeline`: `/agent-workflow:pipeline <note>` carries a map ticket or backlog item from spec to
  approved tickets. It asks before it opens a run and publishes nothing before your yes at Gate 1. The
  stages after Gate 1 (implement, docs, review) are not in yet.
- The README and the plugin descriptions name the stages in their real order: docs come before review.
- Merge hook: Claude asks before every `gh pr merge` and every push to the remote's default branch,
  `main`, `master` or `develop`, also in auto and bypassPermissions mode and for background agents.
  Force pushes are blocked. It prevents accidents, not deliberate bypassing (limits in the README),
  applies to all your Claude sessions while the plugin is enabled, and needs `python3`.
- New skill `triage-work-items`: an agent shows its proposals for waiting tickets, backlog items and
  candidates as a table, you answer in chat ("ok, 3 low, 5 drop"), and it updates the notes. Runs at
  the end of a session or as a round of at most 10 items, and works old backlog tables off bit by bit.
- Work item fields: only a project's maintainer confirms proposals (`triaged: true`), and candidates have
  their own short list of fields.
- Agents may open pull requests in this repo; every merge still needs a human's yes.
- Work item fields reference (`docs/work-item-fields.md`): one set of frontmatter fields for tickets
  and backlog items, with a checklist for skills. Includes `needs_you`, the question that stopped an
  agent and that only a human can answer.
- Plugin skeleton: manifest, local marketplace, agent instructions, MIT license.
