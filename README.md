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
