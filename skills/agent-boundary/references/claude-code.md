# Claude Code Integration

Use this skill with Claude Code when dynamic workflows, agent teams, subagents,
or worktrees are doing parallel coding work.

## Positioning

Claude Code can orchestrate agents. Agent Boundary supplies the ownership
contract:

- which files each teammate or subagent may edit
- which files are leader-only
- which validation commands each owner must run
- whether a returned diff violated scope

## Prompt Pattern

Before starting a workflow or team, ask Claude to create or obey the ownership
manifest:

```text
Use the agent-boundary skill. Before spawning workers, create
.agent-boundary/ownership.json with disjoint file ownership, leader-only
integration files, validation commands, and a merge gate. Each worker must edit
only its owned scope and stop if it needs a leader-only hook.
```

For an individual worker:

```text
You are dev-api for batch api-hardening.
Owned files: src/api/**, tests/test_api.py.
Leader-only files: src/app.py, README.md.
Run: pytest tests/test_api.py.
Do not edit leader-only or unowned files. If you need an integration hook, stop
and report the hook instead of editing it.
```

## Hook Ideas

Claude Code hooks can call the bundled checker from lifecycle events. Useful
events include:

- `TaskCreated`: reject tasks with overlapping ownership.
- `TaskCompleted`: validate the worker diff before marking complete.
- `SubagentStop`: check the subagent's changed files.
- `FileChanged`: warn when a changed file is outside the active owner scope.

Keep hook scripts small. They should read the manifest, identify the agent, run
`agent_boundary.py diff`, and return a blocking decision when scope is violated.

## Dynamic Workflow Guidance

Dynamic workflows are strong for orchestration. Do not replace them. Use the
ownership manifest as input to the workflow script or as a preflight artifact
the lead creates before the workflow starts.

For large migrations, split work by file ownership first, then let the workflow
coordinate execution inside those boundaries.

