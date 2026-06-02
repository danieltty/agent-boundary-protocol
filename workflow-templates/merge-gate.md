# Merge Gate

Use this before merging a multi-agent batch.

Batch: `<short-batch-name>`

Leader: `<leader-agent-or-person>`

Target branch: `<branch>`

## Worker Validation

- [ ] Worker `<name>` returned handoff.
- [ ] Worker `<name>` ran declared validation.
- [ ] Worker `<name>` has no unreported leader-only hook.

## Ownership Check

- [ ] Manifest preflight passed.
- [ ] Each worker diff passed scope validation.
- [ ] No worker-owned file was edited by the leader while the worker was active.
- [ ] No leader-only file was edited by a worker.

Commands:

```bash
python tools/agent_boundary.py check --manifest .agent-boundary/ownership.json --repo .
python tools/agent_boundary.py diff --manifest .agent-boundary/ownership.json --agent <worker-name> --from-git <base-branch> --repo .
```

## Review

- [ ] Required reviewer count met.
- [ ] Blocking findings resolved.
- [ ] Accepted risks recorded.

## Tester Validation

- [ ] Required test matrix passed.
- [ ] Build or smoke checks passed.
- [ ] Any failed checks are explained and accepted by the leader.

Validation evidence:

```text
paste short command results or CI links
```

## Decision

- [ ] Merge accepted
- [ ] Rework required

Decision notes:
