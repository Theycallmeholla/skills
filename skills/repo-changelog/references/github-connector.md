# GitHub Connector: Read-Only Evidence Workflow

Use connected GitHub actions to augment local Git, not to substitute PR search for actual branch ancestry. Tool availability may differ by session; discover the current actions and their schemas instead of fabricating arguments. Listed names match the available GitHub connector as of skill creation.

## 1. Identify the repository and baseline

- `mcp__GitHub__get_repo` with `repository_full_name: "OWNER/REPO"` gives repository metadata and default branch.
- `mcp__GitHub__fetch_file` with `repository_full_name`, `path: "CHANGELOG.md"`, and optional `ref` reads the existing changelog. Inspect `package.json`, `pyproject.toml`, `Cargo.toml`, release workflows, or other version manifests only when useful.
- Read GitHub Releases: `mcp__GitHub__fetch({url:"https://api.github.com/repos/OWNER/REPO/releases?per_page=100&page=1"})`. Continue `page=2`, `page=3`, etc. until a shorter-than-page-size or empty page. Separate drafts, prereleases, and published releases. Note each `tag_name`, `published_at`, `created_at`, `target_commitish`, `draft`, `prerelease`, `html_url`; **published_at is not the deploy date**. `target_commitish` does not prove what revision a tag points to after its creation. Resolve the tag ref.
- Read tags: `mcp__GitHub__fetch({url:"https://api.github.com/repos/OWNER/REPO/tags?per_page=100&page=1"})`, paginate. A tag may be annotated; the tags list points to commit-level information while the Git ref and annotated tag metadata require separate reads if needed.
- GitHub Releases are optional. An absent release record does not erase a Git tag, and a tag is not automatically a published release.

## 2. Inspect actual change sets

- `mcp__GitHub__compare_commits({repo_full_name:"OWNER/REPO",base:"BASE",head:"HEAD"})` returns comparison metadata and file stats; check `too_large`, `ahead_by`, and `behind_by`. This is **not** a guaranteed complete commit/PR inventory. A `diverged` result is a signal to determine separate release ancestry.
- `mcp__GitHub__fetch({url:"https://api.github.com/repos/OWNER/REPO/commits?sha=BRANCH&per_page=100&page=1"})` obtains commits on a branch, then paginate until coverage is established. Github's REST compare responses may cap commits, so do not assume a single comparison is exhaustive.
- `mcp__GitHub__search_prs({repository_full_name:"OWNER/REPO",query:"is:merged merged:YYYY-MM-DD..YYYY-MM-DD",topn:100})` can identify likely associated PRs. The query syntax and matching may require adaptation. Search is a discovery aid, not a completeness proof; corroborate each PR's merge/squash commit within the target ancestry. For a release interval with many PRs, page through supported REST collections or split date ranges. The PR's `merged_at` alone doesn't prove which tagged release contains it.
- `mcp__GitHub__fetch_pr({repo_full_name:"OWNER/REPO",pr_number:123})` for title, description, diff and detail. `mcp__GitHub__list_pr_changed_filenames`, `mcp__GitHub__fetch_pr_patch` or `mcp__GitHub__fetch_pr_file_patch` inspect ambiguous change sets; read the actual diff rather than relying on ticket titles. To inspect single commits, use `mcp__GitHub__fetch_commit`.
- Prefer local Git's full DAG and patch inspection if a local checkout is accessible. On conflicting local and GitHub refs, stop and say which SHA belongs to which source before comparing.

## 3. Determine delivery status precisely

- Inspect relevant GitHub deployments (if present) using the permitted read-only GitHub fetch endpoint: `https://api.github.com/repos/OWNER/REPO/deployments?environment=production&per_page=100&page=1`, then `https://api.github.com/repos/OWNER/REPO/deployments/DEPLOYMENT_ID/statuses?per_page=100&page=1`.
- Inspect GitHub Actions workflow runs by ref/sha if relevant, e.g. `https://api.github.com/repos/OWNER/REPO/actions/runs?branch=main&per_page=100&page=1`, or available commit workflow run tools. Logs/status may show a deployment action succeeded; avoid claiming the running server is still at that SHA without live revision confirmation (deployment API, release marker endpoint, server record, etc.).
- Record separately: code present on integration branch, commit reachable from tag, GitHub Release published, staging deployment verified, production deployment verified. If evidence stops at CI success or a deployment status event, label that limitation.

## 4. Connector failure and pagination

- Use only the connected tool and permitted repository resources. Do not assume access to private repos via public web search. If a tool fails with permission/rate limit or returns partial data, disclose it and fall back to accessible local Git, explicit files, or a narrower time window.
- Preserve sources per entry using an internal map: `tag`, `commit SHA`, `PR number`, relevant file/path, and repository-ref SHA. Prefer stable GitHub `html_url` for public/repository-accessible evidence when appropriate.
- Do not expose confidential PR descriptions or internal-only issue URLs in external release notes.
- Never call GitHub write actions (`create_file`, `update_file`, `create_pull_request`, release APIs, `update_ref`, etc.) unless the user explicitly requested repository mutation and the destination branch is unambiguous. Creating the changelog draft does not authorize committing or publishing it.

## 5. Coverage verification

Before saying a release window is complete, confirm:

1. The two boundary refs resolve to commits on the relevant target history, or you have identified and documented branch divergence.
2. The commit list is complete across all pages (or local Git confirms it), with squash/merge/backport duplicates resolved.
3. All published releases and tags in scope were considered, including prereleases when relevant.
4. Existing release notes were read to avoid claiming historical first introduction of a feature that was already available.
5. Any skipped PRs, missing deployment logs, shallow clones, or API limits are explicitly listed as gaps.
