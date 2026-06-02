# Manifest Format

The manifest is JSON so the bundled checker runs with the Python standard
library.

## Required Fields

```json
{
  "batch": "api-hardening",
  "leader": "lead",
  "leader_only": ["src/app.py"],
  "owners": {
    "dev-api": {
      "owns": ["src/api/**", "tests/test_api.py"],
      "validation": ["pytest tests/test_api.py"]
    }
  },
  "merge_gate": {
    "reviewers": 1,
    "tester": true
  }
}
```

## Rules

- `batch` should be stable and short.
- `leader` must not also appear as a worker in `owners`.
- `leader_only` should contain integration hotspots and shared surfaces.
- Every worker needs a non-empty `owns` list.
- A worker's `validation` list should contain commands it must run before
  returning.
- `merge_gate` records the acceptance bar for the batch.

## Glob Behavior

Patterns use Python `fnmatch` against normalized slash paths.

Useful examples:

- `src/api/**`
- `tests/test_api.py`
- `docs/**`
- `*.md`

Be conservative with broad globs. If a pattern may include integration files,
move those files into `leader_only` and check with `--repo .`.

## Checker Commands

Validate manifest shape and resolved overlaps:

```bash
python scripts/agent_boundary.py check --manifest .agent-boundary/ownership.json --repo .
```

Validate a worker diff:

```bash
python scripts/agent_boundary.py diff --manifest .agent-boundary/ownership.json --agent dev-api --from-git main --repo .
```

Validate explicit files:

```bash
python scripts/agent_boundary.py diff --manifest .agent-boundary/ownership.json --agent dev-api --files src/api/routes.py tests/test_api.py
```

