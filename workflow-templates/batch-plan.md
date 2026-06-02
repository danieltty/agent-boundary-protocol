# Batch Plan

Use this before parallel work starts. The leader owns this document.

Batch: `<short-batch-name>`

Leader: `<leader-agent-or-person>`

Base branch: `<branch>`

Target branch: `<branch>`

Ownership manifest: `.agent-boundary/ownership.json`

## Goal

State the outcome in one or two sentences.

- Deliverable:
- Out of scope:
- Success criteria:

## Ownership

Leader-only files:

- `path/or/glob`
- `path/or/glob`

Worker ownership:

| Worker | Owns | Validation |
| --- | --- | --- |
| `dev-api` | `src/api/**`, `tests/test_api.py` | `pytest tests/test_api.py` |
| `dev-storage` | `src/storage/**`, `tests/test_storage.py` | `pytest tests/test_storage.py` |

Ownership rules:

- [ ] Every worker has a disjoint write scope.
- [ ] Leader-only files are not included in worker ownership.
- [ ] Workers know to stop if they need a leader-only hook.
- [ ] Workers know to report unexpected changes in their owned files.

Preflight command:

```bash
python tools/agent_boundary.py check --manifest .agent-boundary/ownership.json --repo .
```

## Worker Prompts

Each worker prompt must include:

- batch name
- owned file globs
- leader-only files
- deliverable
- validation commands
- stop condition for leader-only hooks
- handoff expectations

## Merge Gate

- Required reviewers:
- Tester required: yes/no
- Required validation:
  - `command`
  - `command`

Merge is blocked until:

- [ ] All worker handoffs are complete.
- [ ] Each worker diff passes ownership validation.
- [ ] Required validation commands pass.
- [ ] Review findings are resolved or accepted by the leader.
- [ ] Leader-only integration changes are reviewed.

## Notes

Record known risks, sequencing constraints, or files that may need a follow-up
batch.
