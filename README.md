# agent-workflow

A Claude Code plugin with the skills of Pipeline v1: they carry a clear wayfinder map through
spec → tickets → implement → docs → review. Each skill names its inputs and outputs as plain files,
uses [Matt Pocock's skills](https://github.com/mattpocock/skills) when they are installed and falls
back to a minimal built-in step otherwise, so a non-Claude agent can follow the same steps as a
checklist. Install locally:

```sh
claude plugin marketplace add /path/to/agent-workflow
claude plugin install agent-workflow@agent-workflow
```

## Skills

- `pipeline`: does the stage a piece of work is at, `/agent-workflow:pipeline <path to the ticket or backlog
  note>`. Ships spec and tickets so far, up to the first human gate.
- `triage-work-items`: shows an agent's proposals for waiting tickets, backlog items and candidates as a table
  and writes your answers into the notes.

## Getting changes

- **Installed from a local folder** (as above): Claude Code reads the plugin straight from that folder, from
  whatever branch is checked out there. After a merge, switch that folder to `main` and pull, then start a new session
  or run `/reload-plugins`. No version bump, no plugin update.
- **Installed from GitHub** (`claude plugin marketplace add jh-RLI/agent-workflow`): Claude Code works on a
  copy that stays at the `version` in `.claude-plugin/plugin.json`. A change arrives only after that version
  was raised and the user ran `claude plugin marketplace update agent-workflow` and `claude plugin update
  agent-workflow@agent-workflow`.
