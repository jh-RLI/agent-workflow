# Changelog

Every change adds a line under "Unreleased", written for the people who use the plugin.

## Unreleased

- New skill `pipeline`: `/agent-workflow:pipeline <note>` carries a map ticket or backlog item from spec to
  approved tickets. It asks before it opens a run and publishes nothing before your yes at Gate 1. The
  stages after Gate 1 (implement, docs, review) are not in yet.
- The README and the plugin descriptions name the stages in their real order: docs come before review.
- Agents may open pull requests in this repo; every merge still needs a human's yes.
- Work item fields reference (`docs/work-item-fields.md`): one set of frontmatter fields for tickets
  and backlog items, with a checklist for skills. Includes `needs_you`, the question that stopped an
  agent and that only a human can answer.
- Plugin skeleton: manifest, local marketplace, agent instructions, MIT license.
