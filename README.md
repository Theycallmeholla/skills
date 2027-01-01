# Skills

[![Validate skills](https://github.com/Theycallmeholla/skills/actions/workflows/validate.yml/badge.svg)](https://github.com/Theycallmeholla/skills/actions/workflows/validate.yml)
[![Skills](https://img.shields.io/badge/skills-42-6f42c1)](#skill-index)
[![Spec](https://img.shields.io/badge/spec-Agent%20Skills-0b7285)](#authoring-a-skill)
[![CI](https://img.shields.io/badge/CI-validator%20%2B%20secret%20scan%20%2B%20shellcheck%20%2B%20playwright-2b8a3e)](#continuous-integration)
[![License](https://img.shields.io/badge/license-MIT-blue)](LICENSE)

**42 production skills for Claude** (Claude Code / Cowork) covering codebase audits, test strategy,
UX and conversion reviews, requirements interviews, documentation generation, content production,
and the meta-work of building and maintaining skills themselves.

Every skill is a self-contained folder under `skills/` with a `SKILL.md` (YAML frontmatter +
instructions) plus whatever `references/`, `assets/`, `scripts/`, `evals/`, or `tests/` it needs.
Nothing here depends on anything outside its own folder, so a skill can be copied out one directory
at a time.

| | |
|---|---|
| **Skills** | 42 |
| **Bundled reference files** | 117 |
| **Templates & assets** | 12 |
| **Executable scripts** | 40 (21 Python, 16 shell, 3 Node) |
| **Total files** | 265 |
| **Enforced in CI** | spec validator, secret scan, `shellcheck`, Playwright regression suite |
| **License** | MIT |

---

## The deck

Every main skill is a card. Click one to open its page.

<!-- skill-gallery:start -->
<table>
<tr>
<td valign="top" align="center"><a href="skills/code-audit/"><img src="docs/media/code-audit/thumb.svg" width="180" align="top" alt="Code Audit: Finds what can hurt you in a codebase, ranked."></a><br><a href="skills/whiteboard/"><img src="docs/media/whiteboard/thumb.svg" width="180" align="top" alt="Whiteboard: Maps work too big for one session into tickets."></a><br><a href="skills/ui-oddity-scan/"><img src="docs/media/ui-oddity-scan/thumb.svg" width="180" align="top" alt="UI Oddity Scan: Finds what's off on a page, pinned on screenshots."></a><br><a href="skills/secret-shopper/"><img src="docs/media/secret-shopper/thumb.svg" width="180" align="top" alt="Secret Shopper: A regular customer tries your site, out loud."></a><br><a href="skills/teach/"><img src="docs/media/teach/thumb.svg" width="180" align="top" alt="Teach: How any feature in your code actually works."></a><br><a href="skills/who-let-the-blogs-out/"><img src="docs/media/who-let-the-blogs-out/thumb.svg" width="180" align="top" alt="Who Let The Blogs Out: Plan, interview, write, publish. Every claim checked."></a><br><a href="skills/handoff/"><img src="docs/media/handoff/thumb.svg" width="180" align="top" alt="Handoff: Packs a session so a fresh agent can resume."></a><br><a href="skills/agent-smiths/"><img src="docs/media/agent-smiths/thumb.svg" width="180" align="top" alt="Agent Smiths: Splits a plan so parallel agents never collide"></a><br><a href="skills/team-of-rivals/"><img src="docs/media/team-of-rivals/thumb.svg" width="180" align="top" alt="Team of Rivals: Several models argue it out. Claude checks who's right."></a></td>
<td valign="top" align="center"><img src="docs/media/_spacer.svg" width="180" height="135" align="top" alt=""><br><a href="skills/test-assessment/"><img src="docs/media/test-assessment/thumb.svg" width="180" align="top" alt="Test Assessment: Finds the test gaps that can actually hurt you."></a><br><a href="skills/what-would-bezos-do/"><img src="docs/media/what-would-bezos-do/thumb.svg" width="180" align="top" alt="What Would Bezos Do: What you already built that could earn more."></a><br><a href="skills/slop-scan/"><img src="docs/media/slop-scan/thumb.svg" width="180" align="top" alt="Slop Scan: Spots the AI-generated look on a web page, then strips it out."></a><br><a href="skills/gap-scan/"><img src="docs/media/gap-scan/thumb.svg" width="180" align="top" alt="Gap Scan: Finds the features that should exist but don't."></a><br><a href="skills/eli5-features/"><img src="docs/media/eli5-features/thumb.svg" width="180" align="top" alt="ELI5 Features: Help docs in your app's own words."></a><br><a href="skills/case-study-builder/"><img src="docs/media/case-study-builder/thumb.svg" width="180" align="top" alt="Case Study Builder: Turns finished client work into a case study."></a><br><a href="skills/elihadhd/"><img src="docs/media/elihadhd/thumb.svg" width="180" align="top" alt="ELIHADHD: Answer first. Short steps. One next move."></a><br><a href="skills/are-we-there-yet/"><img src="docs/media/are-we-there-yet/thumb.svg" width="180" align="top" alt="Are We There Yet: Are we still headed the right way, and what's left?"></a></td>
<td valign="top" align="center"><a href="skills/prove-it/"><img src="docs/media/prove-it/thumb.svg" width="180" align="top" alt="Prove It: Proves it shipped before anyone says it did."></a><br><a href="skills/website-audit/"><img src="docs/media/website-audit/thumb.svg" width="180" align="top" alt="Website Audit: Crawl a whole site, score it, prove each finding."></a><br><a href="skills/conversion-audit/"><img src="docs/media/conversion-audit/thumb.svg" width="180" align="top" alt="Conversion Audit: Does every element serve the ONE action?"></a><br><a href="skills/email-deliverability/"><img src="docs/media/email-deliverability/thumb.svg" width="180" align="top" alt="Email Deliverability: Finds why your email lands in spam, then fixes it."></a><br><a href="skills/repo-changelog/"><img src="docs/media/repo-changelog/thumb.svg" width="180" align="top" alt="Repo Changelog: Changelogs that only claim what the history proves."></a><br><a href="skills/nick-saban/"><img src="docs/media/nick-saban/thumb.svg" width="180" align="top" alt="Nick Saban: Builds, scores and enforces your Claude setup."></a><br><a href="skills/cowork-with-codex/"><img src="docs/media/cowork-with-codex/thumb.svg" width="180" align="top" alt="Cowork With Codex: Writes the exact message to send back to Codex"></a><br><a href="skills/overwhelmed/"><img src="docs/media/overwhelmed/thumb.svg" width="180" align="top" alt="Overwhelmed: Slows down, shrinks the world, one step at a time."></a></td>
<td valign="top" align="center"><img src="docs/media/_spacer.svg" width="180" height="135" align="top" alt=""><br><a href="skills/swipe-deck/"><img src="docs/media/swipe-deck/thumb.svg" width="180" align="top" alt="Swipe Deck: Swipe until it knows what you actually want."></a><br><a href="skills/ux-audit/"><img src="docs/media/ux-audit/thumb.svg" width="180" align="top" alt="UX Audit: Finds where people get stuck in a flow."></a><br><a href="skills/fresh-eyes/"><img src="docs/media/fresh-eyes/thumb.svg" width="180" align="top" alt="Fresh Eyes: Tries your product like a total newcomer."></a><br><a href="skills/open-saysai/"><img src="docs/media/open-saysai/thumb.svg" width="180" align="top" alt="Open SaysAI: Can AI answer engines reach, use and cite you?"></a><br><a href="skills/walkthrough-gif/"><img src="docs/media/walkthrough-gif/thumb.svg" width="180" align="top" alt="Walkthrough GIF: Describe a flow, get a re-runnable recording."></a><br><a href="skills/genie-proof-prompts/"><img src="docs/media/genie-proof-prompts/thumb.svg" width="180" align="top" alt="Genie-Proof Prompts: Rewrites a prompt so it can't be twisted."></a><br><a href="skills/cross-exam/"><img src="docs/media/cross-exam/thumb.svg" width="180" align="top" alt="Cross-Exam: Weighs a second opinion without caving or stalling"></a><br><a href="skills/clipboard/"><img src="docs/media/clipboard/thumb.svg" width="180" align="top" alt="Clipboard: Just the message, on your clipboard, ready to paste."></a></td>
</tr>
</table>

33 cards here, plus 9 sub-skills that live on their parent's page (for example Whiteboard, card 05, holds 05a–05d). Each sub-skill can still be installed on its own.
<!-- skill-gallery:end -->

---

## Table of contents

1. [How the skills fit together](#how-the-skills-fit-together)
2. [Quick start](#quick-start)
3. [Skill index](#skill-index)
4. [Workflow chains](#workflow-chains)
5. [Repository layout](#repository-layout)
6. [Authoring a skill](#authoring-a-skill)
7. [Continuous integration](#continuous-integration)
8. [Never-publish list](#never-publish-list)
9. [Conventions that show up everywhere](#conventions-that-show-up-everywhere)
10. [License](#license)

---

## How the skills fit together

```mermaid
flowchart LR
    subgraph DISC["🔍 Discovery & requirements"]
        SW[swipe-deck]
        HS[hot-seat]
        NK[napkin]
        CC[connotation-cop]
        WB[whiteboard]
        WBH[whiteboard-help]
        WWBD[what-would-bezos-do]
    end

    subgraph CODE["🧪 Code & test quality"]
        CA[code-audit]
        TA[test-assessment]
        TS[test-suggest]
        PI[prove-it]
    end

    subgraph UXG["🖥️ Site, UX & conversion"]
        WA[website-audit]
        UX1[ux-audit]
        UO[ui-oddity-scan]
        CV[conversion-audit]
        GS[gap-scan]
        FE[fresh-eyes]
        CS[cover-story]
        SS[secret-shopper]
        OSA[open-saysai]
        SLS[slop-scan]
        ED[email-deliverability]
    end

    subgraph DOC["📚 Documentation"]
        TE[teach]
        EL[eli5-features]
        WG[walkthrough-gif]
        RC[repo-changelog]
    end

    subgraph CONT["✍️ Content"]
        WLT[who-let-the-blogs-out]
        BTI[blog-topic-interview]
        SEO[seo-blog-writer]
        AID[ai-writing-detector]
        CSB[case-study-builder]
    end

    subgraph META["🛠️ Prompting, workflow & repo ops"]
        NS[nick-saban]
        GPP[genie-proof-prompts]
        HO[handoff]
        EA[elihadhd]
        CX[cross-exam]
        AS[agent-smiths]
        CWX[cowork-with-codex]
        TOR[team-of-rivals]
        AWTY[are-we-there-yet]
        OW[overwhelmed]
        CB[clipboard]
    end

    WB -->|ticket type| HS
    WB -->|ticket type| NK
    WB -->|decisions| CC
    WBH -.documents.-> WB
    HS -->|decision log| CC
    NK -->|unclear question| HS
    SW -->|brief| WB

    TA -->|top gaps| TS

    WA -->|top 3 pages| UO
    WA -->|flow friction| UX1
    WA -->|first-visit confusion| FE
    CS -->|spoiler-free brief| FE
    FE -.checked against envelope.-> CS
    SS -.expert follow-up.-> UX1

    BTI -->|opinion packet| SEO
    SEO -.scored by.-> AID
    WLT -.supersedes.-> BTI
    WLT -.supersedes.-> SEO
    WLT -.supersedes.-> AID

    WB -->|snapshot plan| AS
    HO -->|handoff doc| AS
    EA -.lost, not just long.-> OW

    classDef disc fill:#f3e8ff,stroke:#7c3aed,color:#111
    classDef code fill:#e0f2fe,stroke:#0369a1,color:#111
    classDef ux fill:#fef3c7,stroke:#b45309,color:#111
    classDef doc fill:#dcfce7,stroke:#15803d,color:#111
    classDef cont fill:#fce7f3,stroke:#be185d,color:#111
    classDef meta fill:#e5e7eb,stroke:#374151,color:#111
    class SW,HS,NK,CC,WB,WBH,WWBD disc
    class CA,TA,TS,PI code
    class WA,UX1,UO,CV,GS,FE,CS,SS,OSA,SLS,ED ux
    class TE,EL,WG,RC doc
    class WLT,BTI,SEO,AID,CSB cont
    class NS,GPP,HO,EA,CX,AS,CWX,TOR,AWTY,OW,CB meta
```

Solid arrows are real handoffs: one skill produces an artifact another consumes. Dashed arrows are
documentation, scoring, or supersession relationships.

---

## Quick start

**Everything at once, kept up to date (recommended)**

The repo is also a plugin marketplace. Add it once and all 42 skills install together, as
`holla-skills:<skill-name>`, and later changes arrive on their own.

- **Claude app (claude.ai / desktop):** Customize > Plugins > Add > Add marketplace, enter
  `Theycallmeholla/skills`, install **holla-skills**, then turn on *Sync automatically*.
- **Claude Code:** `/plugin install holla-skills --marketplace Theycallmeholla/skills`
  (Claude Code 2.1.275 or later; on older versions run
  `/plugin marketplace add Theycallmeholla/skills`, then `/plugin install holla-skills@theycallmeholla`).

Already copied some of these skills in by hand? Remove those copies, or both versions load.

**Claude Code: one skill**

```bash
git clone https://github.com/Theycallmeholla/skills.git
mkdir -p ~/.claude/skills
cp -R skills/skills/code-audit ~/.claude/skills/
```

Start a new Claude Code session (or run `/reload-skills`) and the skill is available.

To stay on a fixed version, clone a release tag instead: `git clone --branch v1.2.0 https://github.com/Theycallmeholla/skills.git`. What changed in each version is in [CHANGELOG.md](CHANGELOG.md).

**Claude Code: several skills**

Clone the repo once and copy whichever skill folders you want into `~/.claude/skills/`.

**Claude app (Cowork) or ChatGPT**

Build a ready-to-upload zip for one skill, then upload it where the app manages skills:

```bash
cd skills
pip install pyyaml
python3 scripts/build_skills.py --target claude --skill code-audit    # dist/claude/code-audit/skill.zip
python3 scripts/build_skills.py --target chatgpt --skill code-audit   # dist/chatgpt/code-audit/skill.zip
```

Every skill builds for both. A few need a host feature to do their full job (a browser tool, a
terminal, macOS); each skill's page says what it needs. Details: [CROSS_PLATFORM.md](CROSS_PLATFORM.md).

**Invoking a skill.** Most fire from natural language, since the `description` frontmatter is the
trigger surface. Anything with a command-style name can also be called directly: `/teach payments`,
`wltbo write`, `work the board`.

---

## Skill index

One line per skill. Each name opens the skill's page: what it does, what to say, and what it's not for.

### Code quality & testing

- [**code-audit**](skills/code-audit/): nine-phase whole-repo audit (security, quality, performance, dependencies, architecture, tests, docs) into a severity-ranked report with a 7/30/90-day plan
- [**test-assessment**](skills/test-assessment/): audits an existing test suite: what's missing, what's weak, which gaps carry real risk, on a risk × coverage matrix
- [**test-suggest**](skills/test-suggest/): turns one module or one assessment finding into a prioritized list of specific test cases, stopping short of writing code
- [**prove-it**](skills/prove-it/): proves work actually shipped before you claim it did: seven layers from uncommitted code to the analytics event, each ending PASS, FAIL or UNVERIFIED

### Requirements & discovery

- [**swipe-deck**](skills/swipe-deck/): Tinder-style swipe interview with a live saturation meter that decides when it has heard enough, then writes the brief
- [**hot-seat**](skills/hot-seat/): one question per message, each shipped with Claude's own pick, until a plan holds up; emits a decision log
- [**napkin**](skills/napkin/): throwaway code that answers exactly one written design question, then gets deleted
- [**connotation-cop**](skills/connotation-cop/): polices project vocabulary, keeps a `CONTEXT.md` glossary sharp, and books qualifying decisions as numbered ADRs
- [**whiteboard**](skills/whiteboard/): plans work too big for one session as a map of investigation tickets on GitHub Issues; works tickets back-to-back and stops only when you're the blocker
- [**whiteboard-help**](skills/whiteboard-help/): display-only cheat sheet for the whiteboard system: the flow, the exact phrases, the rules, where artifacts live
- [**blog-topic-interview**](skills/blog-topic-interview/): who-let-the-blogs-out's interview step on its own: captures the author's real stances and stories as an Opinion Packet and a per-client opinion bank in `.blog/`
- [**what-would-bezos-do**](skills/what-would-bezos-do/): mines a codebase for assets already built that could produce far more value, gated at five opportunities with a mandatory kill list

### Site, UX & conversion

- [**website-audit**](skills/website-audit/): crawl and scored report on someone else's site, with a screenshot or fact behind every finding and a portable `audit_packet.json` for outreach
- [**ux-audit**](skills/ux-audit/): reconstructs a flow from code, a live app, or a spec, then audits it across 11 phases for confusion, friction, and drop-off
- [**ui-oddity-scan**](skills/ui-oddity-scan/): per-page scan for repeated facts, restated sections, stray text, placeholder copy, and mismatched imagery, with pinned screenshot crops
- [**slop-scan**](skills/slop-scan/): renders a page and answers one question: does it visually have AI-generated-site fingerprints? Measures em dashes, heading accent words, gradients, glow, pills, icon tiles, card rows, rounding, and spacing rhythm, then removes them without swapping in the next cliché
- [**conversion-audit**](skills/conversion-audit/): audits a page against the ONE action it wants, using five cold-read persona agents and a belief-chain map
- [**fresh-eyes**](skills/fresh-eyes/): genuine first-time-user test that protects its own ignorance and logs every confusion at the moment of impact
- [**cover-story**](skills/cover-story/): writes the spoiler-free brief a fresh-eyes tester is handed, plus a sealed envelope of everything deliberately withheld
- [**secret-shopper**](skills/secret-shopper/): a regular customer drives the live site in a real browser, does real tasks, and logs every "what does this do?" in plain words, phone-first
- [**gap-scan**](skills/gap-scan/): finds the features that obviously should exist but don't, as a ranked punch list with a status-carrying `gap_packet.json` that can be rechecked later
- [**email-deliverability**](skills/email-deliverability/): audits and fixes a domain's SPF, DKIM, DMARC, MTA-STS and BIMI, checks a real delivered message from every sender for alignment, tests inbox vs spam with seed sends, and makes DNS changes in a safe order, each one approved first
- [**open-saysai**](skills/open-saysai/): audits how AI search and answer engines crawl, retrieve, and cite a site: per-crawler robots and WAF checks, citation readiness, clean-channel prompt tests, and a portable `ai_visibility_packet.json`

### Documentation

- [**teach**](skills/teach/): traces a feature through the codebase and writes a developer-facing "how X works" doc with real code excerpts
- [**eli5-features**](skills/eli5-features/): reads the code and writes plain-language end-user help docs using the app's actual on-screen wording
- [**repo-changelog**](skills/repo-changelog/): writes `CHANGELOG.md` and release notes from git history and GitHub, evidence behind every line, keeping merged, tagged, published and deployed apart
- [**walkthrough-gif**](skills/walkthrough-gif/): generates a runnable Stagehand + Playwright project that records a browser walkthrough as MP4 and GIF

### Content

- [**who-let-the-blogs-out**](skills/who-let-the-blogs-out/): fourteen-command blog system with per-client memory: brand, intake, plan, interview, verify, brief, write, images, review, revise, export, publish, refresh, autopilot, plus help
- [**seo-blog-writer**](skills/seo-blog-writer/): who-let-the-blogs-out's brief, verify, write, review, and revise steps on their own: SERP teardown, committed reader questions, a verified claim ledger, and a scored draft
- [**ai-writing-detector**](skills/ai-writing-detector/): weighted 0–100 AI-tells scorecard with quoted evidence and fixes ranked by score impact
- [**case-study-builder**](skills/case-study-builder/): mines existing files, asks only the gap questions, and ships web-ready case study copy plus a media plan

### Prompting, workflow & repo ops

- [**nick-saban**](skills/nick-saban/): builds, scores, and hardens the Claude Code harness for a repo (CLAUDE.md, rules, hooks, permissions, CI) across eight commands
- [**genie-proof-prompts**](skills/genie-proof-prompts/): audits a prompt across ten loophole categories, rewrites it airtight, and shows what the genie would have done
- [**handoff**](skills/handoff/): compacts a session into a dense resume-from-zero document, with a redaction sweep and facts separated from assumptions
- [**elihadhd**](skills/elihadhd/): restructures responses for an ADHD brain: TL;DR first, verb-first steps, one recommended path, and it stays in that mode
- [**cowork-with-codex**](skills/cowork-with-codex/): turns your notes plus pasted Codex output into the exact message to send back, with the user's correction always outranking the agent's plan
- [**cross-exam**](skills/cross-exam/): weighs a pasted second opinion (another LLM, a dev, research) point by point as evidence, not orders, and keeps the original task moving instead of stalling in debate
- [**agent-smiths**](skills/agent-smiths/): splits a plan into parallel agent lanes by which files each task writes, hands each lane a ready-to-launch brief, then checks after the run that no agent wandered into another's files; "run it in one go" is a valid answer
- [**are-we-there-yet**](skills/are-we-there-yet/): mid-session checkpoint: pins the original ask, sorts verified from merely reported progress, flags drift and loops with evidence, and lists what must be true before stopping; reports only
- [**overwhelmed**](skills/overwhelmed/): hand-holding mode for when you're lost: stops adding information, explains the one stuck idea from zero, then goes one step per turn and does every step it can itself
- [**clipboard**](skills/clipboard/): puts the message Claude just drafted on the Mac clipboard word for word, plain text for chats and plain plus rich text for emails
- [**team-of-rivals**](skills/team-of-rivals/): runs Claude, Codex, Antigravity and opencode on one task, has them critique each other anonymously, then verifies every split itself and names one winner

---

## Workflow chains

Skills designed to run in sequence. Each arrow is a real artifact handoff.

**Plan something too big for one session**

```
whiteboard (draw)  →  whiteboard (work / run, loops until you're the blocker)
                        ├─ hot-seat ticket   → decision log          ── stops for you
                        ├─ napkin ticket     → QUESTION / ANSWER     ── builds alone, you judge
                        ├─ task  Runs: human → resolution comment    ── stops for you
                        ├─ task  Runs: agent → resolution comment    ── keeps going
                        └─ research ticket   → resolution comment    ── keeps going
                   →  connotation-cop (ADRs + CONTEXT.md glossary)
                   →  whiteboard (snapshot)  →  spec / handoff
```

**Run a plan across several agents at once**

```
plan (pasted, file, whiteboard snapshot, or handoff doc)
   →  agent-smiths split  →  lane file (.agent-smiths/<plan>.json) + one brief per lane
                             (or "run it in one go" when splitting would cost more than it saves)
   →  you launch the lanes, each in its own git worktree
   →  agent-smiths land   →  collisions, violations, safe-to-merge list, which lanes can start next
```

**Inherit or evaluate a codebase**

```
code-audit       →  findings report + 7/30/90-day plan
test-assessment  →  risk × coverage matrix  →  test-suggest (top gaps)  →  you write the tests
```

**Ship a site and prove it works**

```
code-audit            (only if it has custom code or logins)
   →  secret-shopper    (a regular customer tries the real tasks, phone-first; its own chat)
   →  ui-oddity-scan    (home and the main money page: copy and layout oddities)
   →  conversion-audit  (does every element serve the ONE action?)
   →  email-deliverability  (after launch: does the mail arrive?)

add ux-audit for one confusing flow, or cover-story → fresh-eyes for a zero-context read
```

**Show a lead what's wrong with their site**

```
website-audit  →  audit_packet.json + summary  →  your outreach
```

**Write something publishable under a real name**

```
who-let-the-blogs-out:
  brand → plan → interview → brief → verify → write ⇒ review → revise ⇒ review → publish
                                                │
                                                └ images (asset plan, any time after a draft)

  write, revise, and refresh each chain into review automatically (⇒),
  so a draft never reaches the author unscored. refresh re-enters the loop for aging posts.
```

The standalone `blog-topic-interview → seo-blog-writer → ai-writing-detector` chain is the same
pipeline split into single steps, for setups that install only one or two of them.
`blog-topic-interview` and `seo-blog-writer` carry byte-identical copies of `who-let-the-blogs-out`'s
rule files and write the same `.blog/` state, so a project can move to the full system without
migrating anything. `ai-writing-detector` scores any text and saves nothing. Each standalone runs
on its own even when `who-let-the-blogs-out` is installed; it hands off only when you're working
in `who-let-the-blogs-out`, whose aliases route those names to `interview`, `brief` + `write`, and
`review`.

The copies are listed in `shared-files.yaml`. Edit the original in `who-let-the-blogs-out`, then run
`python3 scripts/sync_shared.py`; `validate_skills.py` fails the build when a copy has drifted.

**Keep a repo's Claude setup honest**

```
nick-saban:  gameplan → work → watch-film → check-playbook → adjust / drill / decline
```

---

## Repository layout

```
.
├── .github/workflows/
│   ├── validate.yml                 # CI: validators, package builds, secret scan, shellcheck, swipe-deck tests
│   └── skill-cards.yml              # builds the trading cards after a merge to main
├── .publish-denylist                # hard block: skills that must never land here
├── shared-files.yaml                # files one skill owns and others carry copies of
├── platforms/compatibility.yaml     # which skills need a ChatGPT adaptation
├── scripts/
│   ├── validate_skills.py           # the spec validator CI runs
│   ├── validate_cross_platform.py   # checks the platform declarations
│   ├── build_skills.py              # builds the Claude and ChatGPT zips into dist/
│   ├── sync_shared.py               # refreshes the copies listed in shared-files.yaml
│   └── build_skill_cards.py         # builds the cards under docs/media/
├── docs/media/<skill-name>/         # card art and example images for each skill's page
├── skills/
│   └── <skill-name>/
│       ├── SKILL.md                 # required: YAML frontmatter + instructions
│       ├── README.md                # the skill's page on GitHub (not loaded by the skill)
│       ├── references/              # loaded on demand, not up front
│       ├── assets/                  # templates and report skeletons
│       ├── scripts/                 # deterministic work (shell / Python / Node)
│       ├── evals/                   # scenario tests (nick-saban)
│       └── tests/                   # runtime regression suites (swipe-deck)
├── CHANGELOG.md                     # what changed in each release
├── CROSS_PLATFORM.md                # how the Claude and ChatGPT builds work
├── LICENSE
└── README.md                        # the index CI checks against skills/
```

---

## Authoring a skill

Create `skills/<name>/SKILL.md`, add a README bullet, add its card images, and run the validator
before opening a PR.

```bash
pip install pyyaml
python3 scripts/validate_skills.py .
```

### Frontmatter

Only six keys are allowed. Anything else fails the build.

| Key | Required | Rules |
|---|---|---|
| `name` | yes | Must equal the folder name. Under 64 chars, lowercase alphanumeric with single hyphens, and must not contain `anthropic` or `claude`. |
| `description` | yes | Under 1024 chars (warns above 950). This is the trigger surface: write what it does *and* the literal phrases that should fire it. |
| `license` | no | e.g. `MIT`. |
| `compatibility` | no | Runtime requirements; see `walkthrough-gif`'s Node / ffmpeg / gifski note. |
| `metadata` | no | A free-form map for your own notes, e.g. `argument-hint`. Claude Code doesn't act on what's in it, so a setting placed here has no effect. |
| `allowed-tools` | no | Narrow the tool surface, e.g. `Bash(python3 scripts/tells_metrics.py *)`. |

### Body rules

The `SKILL.md` body must stay under 500 lines (warns above 400). Push depth into `references/` and
load it on demand. That is the single most common shape in this repo, and the reason a short
router like `who-let-the-blogs-out` can carry two dozen reference files.

Every `scripts/…`, `references/…`, or `assets/…` path written in backticks in the body must actually
exist. The validator resolves them, so a renamed file fails CI instead of failing silently at
runtime.

### Card images

Every new skill needs a picture card, front and back, on its page. Write
`docs/media/<name>/card.json`, add a picture prompt to `docs/media/prompts.json`, and show both
sides at the top of `skills/<name>/README.md`. The validator fails without them. The picture itself
is made automatically after the merge. Details: [docs/media/README.md](docs/media/README.md).

### README index

The validator enforces exactly one `- [**skill-name**](skills/skill-name/): what it does` bullet per skill folder, with no orphans in
either direction: a new skill without a bullet fails, and a bullet without a folder fails. Add
yours to [Skill index](#skill-index) under the right `###` category.

> **Careful:** the validator treats any line starting with `- **lowercase-hyphenated**` (linked or not) as a skill
> entry. Don't open a bullet elsewhere in this README with a bold lowercase word, or CI will read it
> as a skill that doesn't exist.

### Pull request checklist

1. `python3 scripts/validate_skills.py .` passes with zero errors.
2. `shellcheck -S warning` is clean on any new `.sh`.
3. A README bullet exists, in the right category.
4. No credentials, client names, or business-sensitive data anywhere in the folder.
5. If the skill hands off to or receives from another skill, both `SKILL.md` files say so.

---

## Continuous integration

`.github/workflows/validate.yml` runs on every push to `main` and every pull request, in two jobs.

**`validate`**: Ubuntu, Python 3.12

| Step | What it enforces |
|---|---|
| Spec validator | Frontmatter keys, name/folder match, description and body limits, referenced-file existence, denylist, README index, shared-file copies in sync |
| Card build | Every skill's `card.json` builds into a card without error |
| Cross-platform checks | The platform declarations are valid, and every skill builds as both a Claude and a ChatGPT package |
| Secret scan | Fails on `sk-ant-…`, `ghp_…`, `xox[baprs]-…`, `AIza…`, and PEM private key headers anywhere under `skills/` |
| Shellcheck | Every `.sh` under `skills/` and `scripts/`, at `-S warning` |

**`swipe-deck-tests`**: Ubuntu, Node 20, Playwright + Chromium

Runs `skills/swipe-deck/tests/run.js`: roughly 30 checks against `assets/deck.html`, each one a bug
that shipped at least once: `</script>` truncation, multi-deck isolation, one keypress producing
exactly one swipe, undo semantics, inline word editing, saturation meter fill and cap behavior, XSS
in card text, and zero uncaught page errors. The widget has no other safety net, and its failures
are silent: a dead deck looks exactly like a deck waiting for you.

Validator errors fail the build; warnings never do.

---

## Never-publish list

`.publish-denylist` names skills that must never appear in this repo, and CI fails the build if one
does. It is a hard block rather than a convention: it holds even when a sync tool is told to add the
skill, misreads intent, or sweeps a directory automatically.

Entries are shell globs, so a prefix like `some-prefix-*` covers future additions without naming
them one by one. Add the line **before** anything private goes near a sync.

CI checks skill folders and the places their files can land (`docs/media/`, `dist/`, `platforms/`),
but CI only runs once a push is public. `scripts/hooks/pre-push` runs the same check on every commit
being pushed, before anything leaves the machine. Install it once per clone:
`ln -sf ../../scripts/hooks/pre-push .git/hooks/pre-push`.

---

## Conventions that show up everywhere

A few patterns recur across the collection, and they explain why the skills read the way they do.

**Thin router, fat references.** `SKILL.md` holds doctrine and routing; depth lives in `references/`
and loads only when its command runs. `who-let-the-blogs-out`, `nick-saban`, and `ux-audit` are the
clearest examples.

**Reads / Writes / Stops-at.** Multi-command skills declare, per command, what it reads, what it
writes, and where it must stop. That boundary is what keeps commands from quietly doing each other's
jobs.

**Deterministic first, judgment second.** Where something is countable, a script counts it and emits
JSON, then Claude judges. `ai-writing-detector`, `website-audit`, and `ui-oddity-scan` all run this
two-layer split, and the scripts deliberately refuse to produce verdicts of their own.

**Evidence or it didn't happen.** Findings cite `file:line`, a screenshot path, or a quote.
`code-audit`, `website-audit`, and `ux-audit` all require the top findings to be re-verified before
they're reported.

**Refusal is a valid outcome.** `test-suggest` refuses a target it can't name. `fresh-eyes` counts getting stuck as a result.
A skill that can't say no isn't giving you information.

**Never silently repair.** State drift gets reported, not fixed as a side effect. Nothing erodes
trust faster than running a small command and finding it rewrote six files.

---

## License

[MIT](LICENSE)
