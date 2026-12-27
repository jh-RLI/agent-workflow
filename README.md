# agent-workflow

A Claude Code plugin with the skills of Pipeline v1: they carry a clear wayfinder map through
spec → tickets → implement → review → docs. Each skill names its inputs and outputs as plain files,
uses [Matt Pocock's skills](https://github.com/mattpocock/skills) when they are installed and falls
back to a minimal built-in step otherwise, so a non-Claude agent can follow the same steps as a
checklist. Install locally:

```sh
claude plugin marketplace add /path/to/agent-workflow
claude plugin install agent-workflow@agent-workflow
```

## Merge hook

While the plugin is enabled, a hook checks every shell command Claude is about to run, in every
repository:

- **Asks you first:** `gh pr merge`, and any push to the remote's default branch, `main`, `master` or
  `develop`. This also holds in auto and bypassPermissions mode and for background agents.
- **Blocks:** every force push, `--force-with-lease` included.

It needs `python3` on the `PATH`; without it, commands run unchecked. It recognises commands by their
text, so it prevents accidents, not deliberate bypassing: aliases, scripts, `bash -c "..."`,
`git --git-dir` and `gh api` get past it. Test: `python3 -m unittest discover tests`.
