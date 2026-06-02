# Protocol

Agent Boundary Protocol defines a batch-level ownership contract for parallel
AI coding work.

## Concepts

**Batch**

A bounded unit of parallel work. A batch should be small enough that every
worker can return a reviewable change set and validation result.

**Leader**

The coordinator for sequencing, integration decisions, shared files, and the
merge gate.

**Worker**

An implementation agent with a declared write scope and validation commands.

**Leader-only file**

A file that workers must not edit during the batch. These are usually CLI
entrypoints, application wiring, generated documentation, release notes, or
other merge hotspots.

**Ownership scope**

The file globs a worker may edit in a batch.

**Merge gate**

The conditions that must pass before the batch is accepted.

## Required Manifest Fields

- `batch`: stable batch name
- `leader`: leader identifier
- `leader_only`: file globs reserved for the leader
- `owners`: worker ownership map
- `merge_gate`: review and test requirements

## Hard Rules

1. A file may have only one worker owner in a batch.
2. Worker ownership must not overlap leader-only files.
3. A worker may not edit files outside its declared ownership scope.
4. A worker that needs a leader-only hook should stop and report the required hook.
5. The leader should not edit a worker-owned file while that worker is active.
6. The merge gate should include the validation commands needed to trust the batch.

## Drift Handling

Ownership drift means a worker changed a file outside its scope, two workers
claim the same file, or a leader-only file was edited outside leader integration.

Recommended response:

1. Freeze the batch.
2. Save the dirty diff outside the batch if salvage is useful.
3. Decide whether to integrate the drift, discard it, or re-scope ownership.
4. Rewrite the manifest before restarting affected work.

Do not keep parallel work running while ownership is unclear.

## Manifest Format

The first checker uses JSON so it runs without third-party dependencies. The
schema is designed to map cleanly to YAML if a project wants YAML manifests.

