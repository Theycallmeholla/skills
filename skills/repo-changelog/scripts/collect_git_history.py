#!/usr/bin/env python3
"""Collect read-only, bounded, structured Git evidence for human-reviewed changelogs.

This script does not write to the repository, infer releases, or claim deployments.
Only the stdout/--output JSON artifact is generated.
"""

from __future__ import annotations

import argparse
import json
import re
import subprocess
import sys
from pathlib import Path
from urllib.parse import urlsplit


class GitError(RuntimeError):
    pass


def git(repo: Path, *args: str, check: bool = True) -> str:
    command = ["git", "-C", str(repo), *args]
    try:
        proc = subprocess.run(command, capture_output=True, text=True, encoding="utf-8", errors="replace", check=False)
    except FileNotFoundError as exc:
        raise GitError("git executable was not found") from exc
    if check and proc.returncode:
        msg = proc.stderr.strip().splitlines()
        raise GitError(f"git {args[0]} failed: {msg[-1] if msg else 'unknown error'}")
    return proc.stdout


def git_ok(repo: Path, *args: str) -> bool:
    return subprocess.run(["git", "-C", str(repo), *args], capture_output=True, check=False).returncode == 0


def sha_for(repo: Path, ref: str) -> str:
    if not ref or ref.startswith("-"):
        raise GitError("ref must be nonempty and must not start with '-'")
    sha = git(repo, "rev-parse", "--verify", f"{ref}^{{commit}}").strip()
    if not re.fullmatch(r"[0-9a-f]{40,64}", sha):
        raise GitError(f"could not resolve commit ref {ref!r}")
    return sha


def safe_origin_and_github(repo: Path) -> tuple[str | None, str | None]:
    origin = git(repo, "config", "--get", "remote.origin.url", check=False).strip()
    if not origin:
        return None, None
    host = path = None
    if "://" in origin:
        parsed = urlsplit(origin)
        host = parsed.hostname
        path = parsed.path.lstrip("/")
    else:
        match = re.fullmatch(r"(?:[^@\s]+@)?([^:\s]+):(.+)", origin)
        if match:
            host, path = match.groups()
    if not host or not path:
        return None, None  # Never echo an unrecognized URL that might contain a credential.
    clean = f"{host}/{path}"
    github = None
    if host.lower() == "github.com":
        name = path.removesuffix(".git")
        if re.fullmatch(r"[A-Za-z0-9_.-]+/[A-Za-z0-9_.-]+", name):
            github = name
    return clean, github


def list_files(repo: Path, sha: str, parents: list[str]) -> list[dict[str, str]]:
    if parents:
        raw = git(repo, "diff", "--name-status", "-z", "-M", parents[0], sha)
    else:
        raw = git(repo, "diff-tree", "--root", "--no-commit-id", "--name-status", "-r", "-z", sha)
    pieces = raw.split("\x00")
    changes = []
    i = 0
    while i < len(pieces) and pieces[i]:
        status = pieces[i]
        if status[:1] in ("R", "C"):
            if i + 2 >= len(pieces):
                raise GitError(f"could not parse rename/copy in {sha}")
            changes.append({"status": status, "old_path": pieces[i + 1], "path": pieces[i + 2]})
            i += 3
        else:
            if i + 1 >= len(pieces):
                raise GitError(f"could not parse changed file in {sha}")
            changes.append({"status": status, "path": pieces[i + 1]})
            i += 2
    return changes


def list_tags(repo: Path, until_sha: str, max_tags: int) -> tuple[list[dict], int, bool]:
    names = git(repo, "tag", "--merged", until_sha).splitlines()
    first_parent = git(repo, "rev-list", "--first-parent", until_sha).splitlines()
    positions = {sha: i for i, sha in enumerate(first_parent)}
    # Keep the full list count visible even if tag metadata is limited.
    tags = []
    for name in names[:max_tags]:
        ref = f"refs/tags/{name}"
        sha = sha_for(repo, ref)
        type_name = git(repo, "cat-file", "-t", ref).strip()
        tagger_date = None
        if type_name == "tag":
            tagger_date = git(repo, "for-each-ref", "--format=%(taggerdate:iso8601-strict)", ref).strip() or None
        commit_date = git(repo, "show", "-s", "--format=%cI", sha).strip()
        tags.append({
            "name": name,
            "sha": sha,
            "annotated": type_name == "tag",
            "tagger_date": tagger_date,
            "commit_date": commit_date,
            "first_parent_position": positions.get(sha),
        })
    # Alphabetical output intentionally makes no assertion about release order.
    return tags, len(names), len(names) > max_tags


def collect(repo: Path, since: str | None, until: str, max_commits: int, max_files: int, max_tags: int) -> dict:
    if not git_ok(repo, "rev-parse", "--is-inside-work-tree"):
        raise GitError(f"not a Git worktree: {repo}")
    until_sha = sha_for(repo, until)
    since_sha = sha_for(repo, since) if since else None
    if since_sha and not git_ok(repo, "merge-base", "--is-ancestor", since_sha, until_sha):
        raise GitError(f"boundary {since!r} is not an ancestor of {until!r}; do not mix divergent release histories")
    revision = f"{since_sha}..{until_sha}" if since_sha else until_sha
    total = int(git(repo, "rev-list", "--count", revision).strip())
    log = git(repo, "log", "--topo-order", f"--max-count={max_commits}",
              "--format=%x1e%H%x1f%P%x1f%cI%x1f%aI%x1f%s%x1f%b", revision)
    commits = []
    warnings = []
    files_shortened = 0
    for record in log.split("\x1e"):
        record = record.strip("\n")
        if not record:
            continue
        cols = record.split("\x1f", 5)
        if len(cols) != 6:
            raise GitError("unexpected commit message delimiter; inspect raw git log manually")
        sha, parents_raw, committed_at, authored_at, subject, body = cols
        parents = parents_raw.split() if parents_raw else []
        changes = list_files(repo, sha, parents)
        if len(changes) > max_files:
            files_shortened += 1
        commits.append({
            "sha": sha,
            "parents": parents,
            "committed_at": committed_at,
            "authored_at": authored_at,
            "subject": subject,
            "body": body.strip(),
            "changed_file_count": len(changes),
            "changed_files_complete": len(changes) <= max_files,
            "changed_files": changes[:max_files],
        })
    if len(commits) < total:
        warnings.append(f"Only {len(commits)} of {total} commits included. Split the range or raise --max-commits before publishing.")
    if files_shortened:
        warnings.append(f"File lists truncated on {files_shortened} commits. Raise --max-files-per-commit or inspect those commits.")
    if git(repo, "rev-parse", "--is-shallow-repository").strip() == "true":
        warnings.append("Shallow clone: historical tags/commits may be missing. Fetch missing history before claiming completeness.")
    status = git(repo, "status", "--porcelain", "--untracked-files=no")
    if status.strip():
        warnings.append("Working tree has tracked modifications. Collector reads committed history only.")
    tags, tag_count, tags_shortened = list_tags(repo, until_sha, max_tags)
    if tags_shortened:
        warnings.append(f"Only {len(tags)} of {tag_count} reachable tags included. Raise --max-tags to inspect full release history.")
    if any(t["first_parent_position"] is None for t in tags):
        warnings.append("Some reachable tags are outside the selected ref's first-parent chain; determine their branch/release lineage before forming ranges.")
    origin, github_repo = safe_origin_and_github(repo)
    branch_name = git(repo, "symbolic-ref", "--quiet", "--short", "HEAD", check=False).strip() or None
    return {
        "schema_version": 1,
        "source": "local-git-readonly",
        "repository": {
            "path": str(repo.resolve()),
            "branch_checked_out": branch_name,
            "origin_sanitized": origin,
            "github_full_name_candidate": github_repo,
        },
        "window": {
            "since_exclusive": since,
            "since_sha": since_sha,
            "until_inclusive": until,
            "until_sha": until_sha,
            "selection": "all ancestors (topological), not first-parent-only",
        },
        "coverage": {
            "total_commits": total,
            "included_commits": len(commits),
            "commits_complete": len(commits) == total,
            "reachable_tags": tag_count,
            "included_tags": len(tags),
            "tags_complete": not tags_shortened,
            "file_lists_complete": files_shortened == 0,
        },
        "tags": tags,
        "commits": commits,
        "warnings": warnings,
    }


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--repo", type=Path, default=Path("."), help="Local Git worktree (default: cwd)")
    parser.add_argument("--since", help="Exclusive prior release tag/commit boundary")
    parser.add_argument("--until", default="HEAD", help="Inclusive target tag/branch/commit (default: HEAD)")
    parser.add_argument("--max-commits", type=int, default=500)
    parser.add_argument("--max-files-per-commit", type=int, default=150)
    parser.add_argument("--max-tags", type=int, default=250)
    parser.add_argument("--output", type=Path, help="Write JSON outside repo or to an intentional path; otherwise stdout")
    args = parser.parse_args()
    if min(args.max_commits, args.max_files_per_commit, args.max_tags) < 1:
        parser.error("--max-commits, --max-files-per-commit, and --max-tags must be >= 1")
    try:
        inventory = collect(args.repo, args.since, args.until, args.max_commits, args.max_files_per_commit, args.max_tags)
    except GitError as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 2
    payload = json.dumps(inventory, ensure_ascii=False, indent=2) + "\n"
    if args.output:
        args.output.parent.mkdir(parents=True, exist_ok=True)
        args.output.write_text(payload, encoding="utf-8")
        print(f"Saved {args.output}: {inventory['coverage']['included_commits']}/{inventory['coverage']['total_commits']} commits", file=sys.stderr)
        for warning in inventory["warnings"]:
            print(f"warning: {warning}", file=sys.stderr)
    else:
        sys.stdout.write(payload)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
