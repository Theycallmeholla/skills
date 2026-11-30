# Repo Changelog

<p align="center">
  <img src="../../docs/media/repo-changelog/front.svg" alt="Repo Changelog card front: Changelogs that only claim what the history proves." width="48%">
  <img src="../../docs/media/repo-changelog/back.svg" alt="Repo Changelog card back: reads commits, PRs, tags and releases, groups them into user-facing changes with evidence, and keeps merged, tagged, published and deployed apart" width="48%">
</p>

> **TL;DR:** Point it at a repo and it writes `CHANGELOG.md` and release notes from what actually changed, with evidence behind every line. It keeps "merged", "tagged", "published" and "deployed" separate, so nothing is called live without proof.

## Say this

`generate a changelog` · `what changed since the last release` · `write release notes` · `summarize shipped features` · `catch up the changelog` · `audit version history`

## Five different things

The rule the whole skill is built on:

| Status | Proven by |
|---|---|
| **Merged** | The commit is on the target branch |
| **Tagged** | A Git tag points at it |
| **Published** | A GitHub Release exists (its date is publication, not deployment) |
| **Staged** | A deployment record for staging |
| **Production deployed** | A deployment record or live revision for production. A green CI run or a branch called `production` is not proof |

## How it runs

```mermaid
flowchart TB
    A["1 · Scope<br/>repo · branch · since when"] --> B["2 · Read existing records<br/>CHANGELOG, releases, tags"]
    B --> C["3 · Collect evidence<br/>local git + GitHub"]
    C --> D["4 · Reconcile<br/>squashes, reverts, force-pushes"]
    D --> E["5 · Release windows<br/>checked by ancestry"]
    E --> F["6 · Separate Unreleased"]
    F --> G["7 · Group into<br/>user-facing changes"]
    G --> H["8 · Write CHANGELOG.md<br/>+ release notes"]
    H --> I["9 · Check every line<br/>against its evidence"]

    classDef gate fill:#12371F,stroke:#1D1A16,color:#F6F1E7
    classDef step fill:#DFF1E3,stroke:#1D1A16,color:#1D1A16
    classDef out fill:#F6F1E7,stroke:#1D1A16,color:#1D1A16,stroke-width:3px
    class A gate
    class B,C,D,E,F,G step
    class H,I out
```

## What you get

A `CHANGELOG.md` in Keep a Changelog style (or your repo's existing style), plus one release-notes file per confirmed release and `release-notes/UNRELEASED.md`. From the skill's writing standard:

```markdown
# Release 1.7.0

**Source:** GitHub Release published 2026-10-21; tag `v1.7.0` at `<full SHA>`
**Production deployment:** Not verified

## Highlights
A brief description of the meaningful changes and who benefits.

## New and improved
- Administrators can preview employee dashboards without switching accounts.

## Breaking changes and required actions
- None identified in reviewed changes.

## Evidence and coverage
- PR #142; commit `abc1234`
- Compared `<PREVIOUS_SHA>..<RELEASE_SHA>`; 18 of 18 commits reviewed.
```

<sub>Illustrative, from <a href="references/writing-standard.md"><code>references/writing-standard.md</code></a>; the version, date and PR are placeholders.</sub>

It closes with a coverage statement: repo, ref and SHA, release windows, how many commits and PRs were checked, any gaps, and which deployment statuses were actually verified.

## Stat sheet

| | |
|---|---|
| **Input** | A local Git repo, a GitHub repo through the connector, or both |
| **Output** | `CHANGELOG.md` and release notes, or copy-ready drafts without write access |
| **Categories** | Added, Changed, Fixed, Security, Deprecated, Removed, Performance, Infrastructure, Documentation, Internal (only when evidence supports them) |
| **Never** | Invents a version or date, celebrates reverted work, pushes, tags, or publishes as a side effect |
| **Needs** | `git`, and Python 3.9+ for the helper script. The GitHub side is optional: without a connector it works from local Git and says what it could not see |
| **Ships with** | `scripts/collect_git_history.py` (read-only, JSON with coverage warnings) and its tests, two references |

## Plays well with

- **[prove-it](../prove-it/)**: proves a release is actually live before the notes say so

---

<sub><a href="../../README.md#skill-index">← All skills</a> · <a href="SKILL.md">Read the SKILL.md</a></sub>
