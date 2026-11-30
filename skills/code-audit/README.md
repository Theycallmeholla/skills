# Code Audit

<p align="center">
  <img src="../../docs/media/code-audit/front.svg" alt="Code Audit card front: finds what can hurt you in a codebase and ranks it" width="48%">
  <img src="../../docs/media/code-audit/back.svg" alt="Code Audit card back: sweeps an entire repo in nine phases, ranks findings Critical to Info, and hands you a fix plan in priority order" width="48%">
</p>

> **TL;DR:** Point it at a repo. You get a report that ranks every problem by how much it can hurt you, with the file and line for each one and a plan for what to fix first.

## Say this

`audit this codebase` · `review this repo` · `security review` · `is my vibe-coded app safe?` · `what's wrong with this codebase` · `due diligence on this project` · `can you eyeball my repo?`

## How it runs

Phase 1 is a gate: nothing gets judged until the inventory exists. On repos over about 100k lines, phases 2, 3 and 5 run as parallel subagents where the environment has them.

```mermaid
flowchart TB
    A["1 · Inventory<br/><i>gate</i>"] --> B["2 · Security"]
    A --> C["3 · Quality"]
    A --> D["4 · Performance"]
    A --> E["5 · Dependencies"]
    A --> F["6 · Architecture"]
    A --> G["7 · Tests & CI"]
    A --> H["8 · Docs & ops"]
    B & C & D & E & F & G & H --> R["9 · Report<br/>ranked findings + plan"]

    classDef gate fill:#0F7C8C,stroke:#1D1A16,color:#F6F1E7
    classDef pass fill:#DCEFF1,stroke:#1D1A16,color:#1D1A16
    classDef out fill:#F6F1E7,stroke:#1D1A16,color:#1D1A16,stroke-width:3px
    class A gate
    class B,C,D,E,F,G,H pass
    class R out
```

## What you get

<p align="center">
  <img src="../../docs/media/code-audit/report.svg" alt="Example report for a fictional project: 1 critical, 2 high, 2 medium, 1 low, 1 info finding, a findings table with file locations, a coverage strip (what was audited in full, sampled or not audited), and a 7/30/90-day plan" width="100%">
</p>
<sub>Illustrative example. The project is fictional; the layout follows <a href="assets/report-template.md"><code>assets/report-template.md</code></a>.</sub>

<details>
<summary><b>What the coverage block looks like</b></summary>

It sits directly under the executive summary, one row per audit area, so you never have to ask whether there is more to audit.

```markdown
**Coverage:**

| Area | Status | Notes |
|------|--------|-------|
| Security | Full | Every route, the auth middleware and all config read; secret scan run on the tree and the last 200 commits |
| Code quality | Sampled | The 10 largest files plus the smell scan; `legacy/` not read, about an hour to finish |
| Performance | Sampled | Every query in `routes/` read; nothing measured under load, a query log would confirm F-03 |
| Dependencies | Full | `npm audit` and `npm outdated` run against the lockfile |
| Architecture | Full | Layering and module boundaries traced from every entry point |
| Testing | Full | All test files and the CI workflow read |
| Docs & operations | Not audited | No access to hosting or logs; needs read access to finish |
```

</details>

<details>
<summary><b>What one expanded finding looks like</b></summary>

```markdown
### F-01 — Hardcoded production database credentials in source

**Severity:** Critical
**Category:** Security
**Location:** `config/db.js:14`

**What it is**
The production database password is written directly in `config/db.js`
and committed to the repository.

**Why it matters**
Anyone with read access to the repo has the production database password,
and git history keeps it even after the line is deleted.

**Evidence**
- `config/db.js:14`: `password: 'P@ssw0rd-2023!',  // ← hardcoded`
- `git log --all -- config/db.js` shows it present since 2022-03
- No `.gitignore` entry for `config/db.js`

**Recommendation**
1. Rotate the credential immediately.
2. Read it from an environment variable; fail at boot if unset.
3. Add a pre-commit secret scanner.
4. Scan git history, not just HEAD.

**Effort to fix:** S
```

</details>

## Stat sheet

| | |
|---|---|
| **Input** | A repo path, a URL to clone, or an uploaded file tree |
| **Output** | Executive summary with a coverage table (what was audited in full, sampled or skipped, and why), findings table, expanded findings with evidence and a fix, a "what's good" section, and a 7/30/90-day plan in priority order |
| **Severity scale** | Critical · High · Medium · Low · Info. Inflation is called out as a failure: a lint issue is never Critical |
| **Rule it lives by** | Every finding cites `file:line` and gets verified first. No speculative alarms |
| **Big repos** | Over ~100k lines or 2,000 files it samples (entry points, auth code, the 10 most-changed files) and says what it skipped |
| **Without a shell** | Still works by reading files; the scripted checks become manual |
| **AI-built apps** | A 30-item checklist for vibe-coded apps on Next.js, Supabase, Firebase, Stripe and LLM APIs: open databases, keys in the browser, unverified payment webhooks, AI bill run-up, and more |
| **Live site** | Give it a URL you own and `probe_live.sh` checks the deployed site with read-only requests: exposed `.git` or `.env`, source maps, secret keys in the shipped JavaScript, open admin tools, headers |
| **Ships with** | `scripts/inventory.sh`, `scan_secrets.sh`, `find_smells.sh`, `deps_check.sh`, `probe_live.sh`, seven reference checklists, the report template |

## Plays well with

- **[test-assessment](../test-assessment/)**: when the audit says "tests are thin", this finds exactly where
- **[test-suggest](../test-suggest/)**: turns a gap into specific test cases

## Not for

Reviewing a diff or pull request (use the built-in `code-review` or `security-review` where your environment has them), or a single function.

---

<sub><a href="../../README.md#skill-index">← All skills</a> · <a href="SKILL.md">Read the SKILL.md</a></sub>
