# Reviewer Report

Use this for a focused review of one returned worker change or one integrated
batch.

Reviewer: `<reviewer-name>`

Batch: `<short-batch-name>`

Reviewed scope: `<worker-or-integration-commit>`

Review focus:

- correctness
- regressions
- missing validation
- ownership violations

## Findings

List findings by severity. Cite files or test areas.

- Severity:
- Location:
- Finding:
- Recommendation:

If no findings:

```text
No blocking findings.
```

## Ownership Review

- [ ] Changed files are inside declared scope.
- [ ] Leader-only files were not edited by workers.
- [ ] Required leader-only hooks were reported instead of edited.
- [ ] Validation commands match the changed behavior.

## Residual Risk

- Untested edge cases:
- Pre-existing issues:
- Acceptable tradeoffs:

## Decision

- [ ] Clear
- [ ] Clear with notes
- [ ] Blocked

Decision notes:
