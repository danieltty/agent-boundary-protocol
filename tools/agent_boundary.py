#!/usr/bin/env python3
"""Check Agent Boundary Protocol manifests and changed files."""

from __future__ import annotations

import argparse
import fnmatch
import json
import subprocess
import sys
from dataclasses import dataclass
from pathlib import Path
from typing import Iterable


@dataclass(frozen=True)
class Manifest:
    batch: str
    leader: str
    leader_only: list[str]
    owners: dict[str, dict[str, list[str]]]
    merge_gate: dict[str, object]


def load_manifest(path: Path) -> Manifest:
    try:
        raw = json.loads(path.read_text(encoding="utf-8"))
    except json.JSONDecodeError as exc:
        raise SystemExit(f"invalid JSON manifest {path}: {exc}") from exc

    required = {"batch", "leader", "leader_only", "owners", "merge_gate"}
    missing = sorted(required - raw.keys())
    if missing:
        raise SystemExit(f"manifest missing required field(s): {', '.join(missing)}")

    if not isinstance(raw["owners"], dict) or not raw["owners"]:
        raise SystemExit("manifest owners must be a non-empty object")

    owners: dict[str, dict[str, list[str]]] = {}
    for owner, data in raw["owners"].items():
        if not isinstance(data, dict):
            raise SystemExit(f"owner {owner!r} must map to an object")
        owns = data.get("owns")
        if not isinstance(owns, list) or not owns:
            raise SystemExit(f"owner {owner!r} must declare a non-empty owns list")
        validation = data.get("validation", [])
        if not isinstance(validation, list):
            raise SystemExit(f"owner {owner!r} validation must be a list")
        owners[owner] = {
            "owns": [require_pattern(item, f"owner {owner!r}") for item in owns],
            "validation": [str(item) for item in validation],
        }

    return Manifest(
        batch=str(raw["batch"]),
        leader=str(raw["leader"]),
        leader_only=[require_pattern(item, "leader_only") for item in raw["leader_only"]],
        owners=owners,
        merge_gate=raw["merge_gate"],
    )


def require_pattern(value: object, context: str) -> str:
    if not isinstance(value, str) or not value:
        raise SystemExit(f"{context} contains an invalid pattern: {value!r}")
    return value


def matches(path: str, patterns: Iterable[str]) -> bool:
    normalized = path.replace("\\", "/")
    return any(fnmatch.fnmatchcase(normalized, pattern) for pattern in patterns)


def owner_matches(manifest: Manifest, path: str) -> list[str]:
    return [
        owner
        for owner, data in manifest.owners.items()
        if matches(path, data["owns"])
    ]


def git_files(repo: Path) -> list[str]:
    result = subprocess.run(
        ["git", "ls-files"],
        cwd=repo,
        text=True,
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        check=False,
    )
    if result.returncode != 0:
        raise SystemExit(result.stderr.strip() or "git ls-files failed")
    return [line for line in result.stdout.splitlines() if line]


def git_diff_files(repo: Path, base: str) -> list[str]:
    result = subprocess.run(
        ["git", "diff", "--name-only", base],
        cwd=repo,
        text=True,
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        check=False,
    )
    if result.returncode != 0:
        raise SystemExit(result.stderr.strip() or "git diff failed")
    return [line for line in result.stdout.splitlines() if line]


def check_manifest(manifest: Manifest, repo: Path | None) -> int:
    errors: list[str] = []

    if manifest.leader in manifest.owners:
        errors.append(f"leader {manifest.leader!r} must not also be a worker owner")

    exact_patterns: dict[str, str] = {}
    for owner, data in manifest.owners.items():
        for pattern in data["owns"]:
            previous = exact_patterns.get(pattern)
            if previous:
                errors.append(
                    f"pattern {pattern!r} is owned by both {previous!r} and {owner!r}"
                )
            exact_patterns[pattern] = owner
            if pattern in manifest.leader_only:
                errors.append(f"worker {owner!r} owns leader-only pattern {pattern!r}")

    if repo:
        for path in git_files(repo):
            owners = owner_matches(manifest, path)
            is_leader_only = matches(path, manifest.leader_only)
            if len(owners) > 1:
                errors.append(f"{path} matches multiple owners: {', '.join(owners)}")
            if owners and is_leader_only:
                errors.append(
                    f"{path} is both leader-only and worker-owned by {owners[0]!r}"
                )

    if errors:
        for error in errors:
            print(f"ERROR: {error}", file=sys.stderr)
        return 1

    print(f"OK: {manifest.batch} ownership manifest is valid")
    return 0


def check_diff(
    manifest: Manifest,
    agent: str,
    files: list[str],
    allow_unowned: bool,
) -> int:
    if agent != manifest.leader and agent not in manifest.owners:
        print(f"ERROR: unknown agent {agent!r}", file=sys.stderr)
        return 1

    errors: list[str] = []
    for path in files:
        is_leader_only = matches(path, manifest.leader_only)
        owners = owner_matches(manifest, path)

        if agent == manifest.leader:
            if owners:
                errors.append(f"{path} is worker-owned by {', '.join(owners)}")
            continue

        if is_leader_only:
            errors.append(f"{path} is leader-only")
        elif agent not in owners:
            if owners:
                errors.append(f"{path} is owned by {', '.join(owners)}, not {agent}")
            elif not allow_unowned:
                errors.append(f"{path} is unowned")

    if errors:
        for error in errors:
            print(f"ERROR: {error}", file=sys.stderr)
        return 1

    print(f"OK: {agent} diff is inside declared ownership")
    return 0


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description=__doc__)
    subparsers = parser.add_subparsers(dest="command", required=True)

    check = subparsers.add_parser("check", help="validate an ownership manifest")
    check.add_argument("--manifest", required=True, type=Path)
    check.add_argument(
        "--repo",
        type=Path,
        help="optional repo path; checks tracked files for resolved overlaps",
    )

    diff = subparsers.add_parser("diff", help="check changed files for one agent")
    diff.add_argument("--manifest", required=True, type=Path)
    diff.add_argument("--agent", required=True)
    diff.add_argument("--files", nargs="*", default=[])
    diff.add_argument(
        "--from-git",
        metavar="BASE",
        help="use git diff --name-only BASE instead of --files",
    )
    diff.add_argument("--repo", type=Path, default=Path.cwd())
    diff.add_argument(
        "--allow-unowned",
        action="store_true",
        help="allow files that match no owner and are not leader-only",
    )

    return parser


def main(argv: list[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)
    manifest = load_manifest(args.manifest)

    if args.command == "check":
        return check_manifest(manifest, args.repo)

    if args.command == "diff":
        files = git_diff_files(args.repo, args.from_git) if args.from_git else args.files
        return check_diff(manifest, args.agent, files, args.allow_unowned)

    parser.error(f"unknown command {args.command}")
    return 2


if __name__ == "__main__":
    raise SystemExit(main())

