# Changelog and Release Notes Writing Standard

## Contents
1. Classification
2. CHANGELOG.md structure
3. Release-note structure
4. Evidence and integrity checklist

## 1. Classification

Prefer a short set of meaningful categories; omit empty headings.

| Category | Use when | Avoid |
|---|---|---|
| Added | A capability became available to the documented audience | Code exists but disabled/undeployed |
| Changed | Existing behavior, UI, policies, APIs, or workflow meaningfully changed | Refactor with no observable behavior change |
| Fixed | Demonstrable defect was corrected | An issue was closed or a commit claims "fix" without verification |
| Security | Vulnerability mitigation, access restrictions, meaningful security hardening | Exposing exploitable or confidential implementation detail |
| Deprecated | Supported capability slated for removal | Immediate removal |
| Removed | Functionality was actually removed from the target release | A proposed removal or unmerged PR |
| Performance | Evidence-backed latency, throughput, capacity, or efficiency gain | Unmeasured "faster" claims |
| Infrastructure | Deployment model, backups, dependencies, scheduling, migrations, monitoring | Ordinary developer churn not worth a changelog entry |
| Documentation | Relevant guides, API docs, or public documentation improved | Typos, formatting, file renames with no user value |
| Internal | Important maintenance/testability/refactors, mainly for maintainers | Noise from formatting, lockfile bumps, merges, lint fixes |

Treat breaking changes as particularly visible: mention affected users, removed fields/endpoints, migration or configuration steps, and compatibility impact. Don't imply backward compatibility without inspection.

If a commit adds a feature then another commit reverts it before the release, exclude it as an addition. If partially reverted, describe only the surviving behavior. Backports should appear only in versions where their changes are reachable. Combine multiple commits for one coherent feature; splitting every commit into a bullet makes a misleading changelog.

## 2. `CHANGELOG.md` structure

Use existing project style when established. Otherwise default to Keep a Changelog-style Markdown, newest section first:

```markdown
# Changelog

All notable changes to this project are documented here.

## [Unreleased]

### Added
- Administrators can preview employee dashboards without switching accounts. (PR #142, commit `abc1234`)

### Fixed
- ...

## [1.7.0] - 2026-10-21

### Added
- ...

### Changed
- ...

### Fixed
- ...

### Infrastructure
- ...
```

The version/date are **illustrative**. Include a date only when tied to verified publication or documented release milestone, never by guessing from the last commit. Label draft/tag-only release statuses clearly in supporting notes. Do not put an untagged/prospective version under a dated release heading unless the user explicitly defines that convention.

Guidance:
- Keep stable headings/version identifiers, existing anchors and comparison links, and prose already curated by humans.
- Keep `Unreleased` at the top for changes not proven to belong to a release; if there are none, retain an empty heading if it matches the existing convention.
- Bullet = one feature or significant change. Use verbs and clear outcomes. Include references when appropriate for the intended audience. URLs are optional in internal notes and may be omitted for client-facing copy.
- Do not say "fixed all", "optimized", "secure", "production ready", or "now live" without specific supporting evidence.
- If publication timing is unknown, use e.g. `## [v1.7.0] (tagged; publication unverified)` rather than manufacturing a calendar date; a release-tag-only section can also be documented in a separate engineering appendix.

## 3. Release-note structure

Create one file per confirmed release (`release-notes/<version>.md`) and a distinct `release-notes/UNRELEASED.md` when applicable, unless the repository has another convention. Release notes focus on outcomes and audience; the changelog acts as the durable structured index.

```markdown
# Release 1.7.0

**Source:** GitHub Release published 2026-10-21; tag `v1.7.0` at `<full SHA>`
**Production deployment:** Not verified

## Highlights
A brief description of the meaningful changes and who benefits.

## New and improved
- Feature-level bullet describing what the reader can now do.

## Fixed
- Defect described by symptom and result, not internal ticket slang.

## Breaking changes and required actions
- List genuine action items, or "None identified in reviewed changes" if reviewed sufficiently.

## Technical changes
- Only important dependency, migration, security, API, or operational changes.

## Evidence and coverage
- PR #142 (`<URL>`); commit `<SHA>`
- Compared `<PREVIOUS_SHA>..<RELEASE_SHA>`; 18 of 18 commits reviewed.
- Any unverified claims, missing artifacts, or deployment gaps.
```

For unreleased notes, use `# Unreleased changes` and explicitly say `Merged into <branch> at <SHA>; not confirmed tagged, published, or deployed`. Do not title this a release or invent a future release date. For client/public notes, prioritize features/fixes over internal mechanics and keep low-level evidence in a short appendix or separate internal provenance record.

For non-GitHub repositories, cite local short SHAs and paths; do not invent PR numbers or web URLs. If no release has occurred, all changes remain `Unreleased`; don't call the first commit "v1.0.0" without evidence.

## 4. Evidence and integrity checklist

Before saving either artifact:

- Match each notable bullet to ≥1 reviewed commit, merged PR, or verified release artifact. Maintain an internal audit map even if links don't appear in client-facing prose.
- Confirm the target SHA, previous and current boundary SHAs, and nonoverlapping ancestry windows.
- Check change *effect*, not only commit title; inspect feature flags, integration calls, migrations and removals where needed.
- Verify claimed dates and delivery states individually. Distinguish `Committed`, `Merged to branch`, `Tagged`, `Published on GitHub`, `Deployed to staging`, `Deployed to production`.
- Compare with existing changelog to prevent duplicates, contradictory entries, or accidental deletion of editorial text.
- Check that secrets, incident details, personal/customer data and sensitive endpoints do not enter public release notes.
- Mention missing tags, incomplete history, opaque commit messages, connector failures, or unverified production explicitly in a short limitations section.
