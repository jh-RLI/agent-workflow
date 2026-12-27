# Changelog

Every change adds a line under "Unreleased", written for the people who use the plugin.

## Unreleased

- Merge hook: Claude asks before every `gh pr merge` and every push to the remote's default branch,
  `main`, `master` or `develop`, also in auto and bypassPermissions mode and for background agents.
  Force pushes are blocked. It prevents accidents, not deliberate bypassing (limits in the README),
  applies to all your Claude sessions while the plugin is enabled, and needs `python3`.
- Agents may open pull requests in this repo; every merge still needs a human's yes.
- Work item fields reference (`docs/work-item-fields.md`): one set of frontmatter fields for tickets
  and backlog items, with a checklist for skills. Includes `needs_you`, the question that stopped an
  agent and that only a human can answer.
- Plugin skeleton: manifest, local marketplace, agent instructions, MIT license. No skills yet.
