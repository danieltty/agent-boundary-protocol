# Agent Boundary Protocol

Agent Boundary Protocol is a lightweight coordination protocol for assigning
file ownership, integration responsibility, validation commands, and merge
gates when multiple AI coding agents work in parallel.

Worktrees isolate environments. Ownership isolates responsibility.

## Why This Exists

Parallel coding agents can move quickly, but they create avoidable risk when
two agents edit the same files, when shared integration files are touched too
early, or when nobody knows which checks make a batch mergeable.

This protocol makes the coordination contract explicit before agents start
working.

## Why It Still Matters

Modern coding tools increasingly include their own orchestration: Codex
`/goal`, Claude Code Dynamic Workflows, subagents, agent teams, background
workers, and worktree isolation. Those features help decide what work runs and
where it runs.

They do not remove the need for an explicit ownership contract.

Whether a batch is driven by Codex, Claude Code, or another agentic coding
tool, the same questions still matter:

- Which agent owns this file?
- Which files are integration-only?
- Is this worker allowed to make this edit?
- Did the returned diff violate scope?
- What validation makes the batch mergeable?

Agent Boundary Protocol is the governance layer around multi-agent coding work:
portable ownership manifests, leader-only integration surfaces, diff checks,
and merge gates that can sit beside whatever orchestrator you already use.

## Core Rules

- Every active batch has one declared ownership manifest.
- Each worker has a disjoint write scope.
- Integration hotspots are leader-only unless explicitly delegated.
- Workers stop and report when they need a leader-only hook.
- The leader integrates shared surfaces after worker work returns.
- A batch is mergeable only after declared validation and review gates pass.
- If ownership drift appears, freeze the batch before continuing.

## Repository Contents

- `protocol.md`: the protocol and operating model
- `schema/ownership.schema.json`: machine-readable manifest schema
- `examples/`: generic ownership manifests
- `workflow-templates/`: reusable batch, handoff, review, and merge-gate forms
- `tools/agent_boundary.py`: dependency-free checker for manifests and diffs
- `skills/agent-boundary/`: installable skill package for applying the protocol
  inside agentic coding tools

## Quick Start

Create an ownership manifest:

```json
{
  "batch": "api-hardening",
  "leader": "lead",
  "leader_only": [
    "src/app.py",
    "README.md"
  ],
  "owners": {
    "dev-api": {
      "owns": [
        "src/api/**",
        "tests/test_api.py"
      ],
      "validation": [
        "pytest tests/test_api.py"
      ]
    }
  },
  "merge_gate": {
    "reviewers": 1,
    "tester": true
  }
}
```

Check the manifest:

```bash
python tools/agent_boundary.py check --manifest examples/python-service/ownership.json
```

Check whether a worker's changed files are inside its ownership scope:

```bash
python tools/agent_boundary.py diff \
  --manifest examples/python-service/ownership.json \
  --agent dev-api \
  --files src/api/routes.py tests/test_api.py
```

Use Git diff directly:

```bash
python tools/agent_boundary.py diff \
  --manifest .agent-boundary/ownership.json \
  --agent dev-api \
  --from-git main
```

## Suggested Workflow

1. The leader writes an ownership manifest for the batch.
2. Run `check` before workers start.
3. Each worker edits only files covered by its `owns` patterns.
4. Each worker runs its declared validation commands.
5. Run `diff` before accepting worker changes.
6. The leader integrates leader-only surfaces.
7. Reviewers and tester clear the merge gate.

## Skill Package

The `skills/agent-boundary/` folder distills the protocol into a compact skill
an agent can load on demand. It includes:

- `SKILL.md`: procedural instructions for parallel coding ownership
- `scripts/agent_boundary.py`: bundled checker
- `templates/ownership.json`: starter manifest
- `references/`: compact manifest and Claude Code integration notes

Install or copy that folder into a compatible skill directory, then ask the
agent to use the `agent-boundary` skill before parallel coding work.

The top-level `examples/` directory contains concrete ownership manifests. The
top-level `workflow-templates/` directory contains blank coordination forms for
batch plans, worker handoffs, reviewer reports, and merge gates.

## Status

This is an initial protocol and checker. It is intentionally small: it does not
try to orchestrate agents, create worktrees, or replace code review.
