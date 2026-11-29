#!/usr/bin/env python3
"""Portable local tests; no GitHub account or network access required."""

from __future__ import annotations

import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

SCRIPT = Path(__file__).resolve().parents[1] / "scripts" / "collect_git_history.py"


def run(*command: str, cwd: Path | None = None, expected: int = 0):
    proc = subprocess.run(list(command), cwd=cwd, capture_output=True, text=True, check=False)
    if proc.returncode != expected:
        raise AssertionError(f"command returned {proc.returncode} instead of {expected}: {' '.join(command)}\n{proc.stderr}")
    return proc


class CollectorTests(unittest.TestCase):
    def setUp(self):
        self.dir = tempfile.TemporaryDirectory(prefix="repo-changelog-test-")
        self.repo = Path(self.dir.name) / "repo"
        self.repo.mkdir()
        run("git", "init", "-b", "main", str(self.repo))
        self.git("config", "user.name", "Skill Test")
        self.git("config", "user.email", "test@example.invalid")
        (self.repo / "README.md").write_text("initial\n")
        self.git("add", "README.md")
        self.git("commit", "-m", "initial repository")
        self.root_sha = self.git("rev-parse", "HEAD")
        self.git("tag", "v1.0.0")
        (self.repo / "feature.txt").write_text("enabled\n")
        self.git("add", "feature.txt")
        self.git("commit", "-m", "feat: add feature")
        self.git("tag", "-a", "v1.1.0", "-m", "v1.1.0 release tag")
        (self.repo / "feature.txt").write_text("fixed\n")
        self.git("add", "feature.txt")
        self.git("commit", "-m", "fix: correct feature")
        self.latest_sha = self.git("rev-parse", "HEAD")

    def tearDown(self):
        self.dir.cleanup()

    def git(self, *args):
        return run("git", *args, cwd=self.repo).stdout.strip()

    def collect(self, *args, expected=0):
        result = run(sys.executable, str(SCRIPT), "--repo", str(self.repo), *args, expected=expected)
        return json.loads(result.stdout) if expected == 0 else result.stderr

    def test_root_commit_files_and_tags(self):
        result = self.collect("--until", "v1.0.0")
        self.assertEqual(result["coverage"]["total_commits"], 1)
        self.assertTrue(result["coverage"]["commits_complete"])
        self.assertEqual(result["commits"][0]["changed_files"], [{"status": "A", "path": "README.md"}])
        self.assertEqual(result["tags"][0]["name"], "v1.0.0")

    def test_release_window_then_unreleased(self):
        released = self.collect("--since", "v1.0.0", "--until", "v1.1.0")
        self.assertEqual(released["coverage"]["total_commits"], 1)
        self.assertEqual(released["commits"][0]["subject"], "feat: add feature")
        unreleased = self.collect("--since", "v1.1.0", "--until", "main")
        self.assertEqual(unreleased["coverage"]["total_commits"], 1)
        self.assertEqual(unreleased["commits"][0]["subject"], "fix: correct feature")
        annotated = next(t for t in released["tags"] if t["name"] == "v1.1.0")
        self.assertTrue(annotated["annotated"])
        self.assertIsNotNone(annotated["tagger_date"])
        self.assertEqual(unreleased["window"]["until_sha"], self.latest_sha)

    def test_truncation_is_explicit(self):
        result = self.collect("--max-commits", "1", "--max-files-per-commit", "1", "--max-tags", "1")
        self.assertEqual(result["coverage"]["total_commits"], 3)
        self.assertFalse(result["coverage"]["commits_complete"])
        self.assertFalse(result["coverage"]["tags_complete"])
        self.assertGreaterEqual(len(result["warnings"]), 2)

    def test_rename_is_recorded(self):
        (self.repo / "docs").mkdir()
        self.git("mv", "README.md", "docs/README.md")
        self.git("commit", "-m", "docs: move readme")
        result = self.collect("--since", "main~1")
        self.assertEqual(result["coverage"]["total_commits"], 1)
        self.assertEqual(result["commits"][0]["changed_files"][0]["old_path"], "README.md")
        self.assertEqual(result["commits"][0]["changed_files"][0]["path"], "docs/README.md")
        self.assertTrue(result["commits"][0]["changed_files"][0]["status"].startswith("R"))

    def test_rejects_divergent_boundaries(self):
        self.git("checkout", "-b", "other", "v1.0.0")
        (self.repo / "other.txt").write_text("other branch\n")
        self.git("add", "other.txt")
        self.git("commit", "-m", "other change")
        self.git("checkout", "main")
        error = self.collect("--since", "other", "--until", "main", expected=2)
        self.assertIn("not an ancestor", error)

    def test_never_exposes_remote_password(self):
        self.git("remote", "add", "origin", "https://bot:sensitive-token@github.com/example/myrepo.git")
        result = self.collect("--since", "v1.1.0")
        self.assertEqual(result["repository"]["github_full_name_candidate"], "example/myrepo")
        self.assertNotIn("sensitive-token", json.dumps(result))

    def test_writes_json_outside_repository(self):
        out = Path(self.dir.name) / "history.json"
        proc = run(sys.executable, str(SCRIPT), "--repo", str(self.repo), "--output", str(out))
        self.assertEqual(proc.stdout, "")
        self.assertTrue(out.is_file())
        self.assertEqual(json.loads(out.read_text())["coverage"]["total_commits"], 3)


if __name__ == "__main__":
    unittest.main()
