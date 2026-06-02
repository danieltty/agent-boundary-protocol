# Worker Handoff

Use this when a worker returns from a batch. The worker should keep it short
and evidence-based.

Worker: `<worker-name>`

Batch: `<short-batch-name>`

Base branch: `<branch>`

Commit or diff reference: `<sha-or-diff>`

## Owned Scope

- `path/or/glob`
- `path/or/glob`

## Summary

- Changed:
- Behavior added or fixed:
- Not changed:

## Changed Files

- `path/file`
- `path/file`

Ownership check:

```bash
python tools/agent_boundary.py diff --manifest .agent-boundary/ownership.json --agent <worker-name> --from-git <base-branch> --repo .
```

## Validation Run

- [ ] `command`
- [ ] `command`

Result:

```text
paste short result or failure summary
```

## Leader-only Hooks Needed

- None.

Or:

- File:
- Required hook:
- Reason worker did not edit it directly:

## Risks Or Follow-ups

- Test gaps:
- Known limitations:
- Suggested next batch:
