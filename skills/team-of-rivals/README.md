# Team of Rivals

<p align="center">
  <img src="../../docs/media/team-of-rivals/front.svg" alt="Team of Rivals card front: Several models argue it out. Claude checks who's right." width="48%">
  <img src="../../docs/media/team-of-rivals/back.svg" alt="Team of Rivals card back: sends one task to several AI command-line tools, has them answer blind and critique each other anonymously, then verifies every split and names one winner" width="48%">
</p>

> **TL;DR:** Runs Claude, Codex, Antigravity and opencode on the same task at the same time. They answer blind, then tear into each other's answers without knowing who wrote what. Claude judges, and it settles every disagreement by checking the files, tests or docs itself, never by counting votes.

## Say this

`/team-of-rivals ask <question>` · `/team-of-rivals review [path]` · `/team-of-rivals build <task>` · `team of rivals` · `ask all the models` · `get codex and agy to weigh in` · `have them argue it out` · `bake-off` · `which model is right`

## Modes

| Command | Mode | What the rivals do |
|---|---|---|
| `/team-of-rivals ask …` | ask | Answer a question, plan, decision or debug theory. Read-only |
| `/team-of-rivals review [path]` | review | Audit code in a repo. Read-only |
| `/team-of-rivals build …` | build | Each one implements in its own git worktree, then they review each other's diffs |
| `/team-of-rivals doctor` | | Shows who's ready, with the real error for anyone who isn't |

## How it runs

```mermaid
flowchart LR
    T["Task file<br/><i>stands alone, no leading opinion</i>"] --> R1["Round 1<br/>blind answers"]
    R1 --> R2["Round 2<br/>anonymous cross-exam"]
    R2 --> B["Brief<br/>Expert A · B · C"]
    B --> J["Claude judges<br/><i>verifies every split</i>"]
    J --> V["Verdict<br/>then reveal who was who"]

    classDef gate fill:#1D2433,stroke:#1D1A16,color:#F6F1E7
    classDef step fill:#E3E7EE,stroke:#1D1A16,color:#1D1A16
    classDef out fill:#F6F1E7,stroke:#1D1A16,color:#1D1A16,stroke-width:3px
    class T gate
    class R1,R2,B,J step
    class V out
```

The experts are lettered at random, so Claude doesn't know which answer is its own until it has written the verdict.

## What you get

The verdict template from the SKILL.md, filled in for a fictional question about a slow page:

```markdown
**TL;DR:** The slow page is an N+1 query in the orders list, not the cache.
**Do this:** Load order items in one query with a join.
**They agreed on:** the cache is warm; the page time is all database.
**They split on:** Expert B blamed a missing index. Checked the query plan: the index is used. B was wrong.
**Best catch:** Expert C spotted the loop calling `getItems()` once per order.
**Scoreboard:** C held up, B folded in round 2.

## Who was who

- Expert A = codex
- Expert B = claude
- Expert C = agy
```

<sub>Fictional run.</sub>

## Each model gets its own coaching

Every rival follows the same house rules: answer first, mark key claims as checked or unchecked, never invent a number, stay under about 1,500 words. On top of that, the runner tells each one about its own habits:

| Rival | Told to |
|---|---|
| `claude` | Put everything in one final message and not lean on what it remembers about you. Your personal output style is off for its session, so its writing doesn't give it away |
| `codex` | Commit to one recommendation, and use web search for outside facts |
| `agy` | Go narrow, and check a number before writing it. If it dies asking for a tool nobody can approve, it gets one retry |
| `opencode` | Do the sums twice. Runs a free model whose provider says it keeps nothing and doesn't train on it |

`stats` shows how each model has done across all your runs.

## Stat sheet

| | |
|---|---|
| **Rivals** | `claude`, `codex`, `agy` by default; `opencode` on request. The same CLI twice with different models is fine |
| **Rounds** | 1 (blind only), 2 (default, adds cross-exam) or 3 (adds rebuttal) |
| **Time** | Usually 2–4 minutes per round, up to 10 on a busy machine |
| **Needs** | The CLIs installed and logged in on a Mac, Python 3.9+, git for build mode |
| **Privacy** | Each rival sends the task to its own vendor, so the task file carries no secrets, keys or client data |
| **Build mode** | Never merges or deletes on its own: it gives you the merge command and asks before cleanup |
| **Ships with** | `SKILL.md`, `scripts/rivals.py` (standard-library Python) |

## Plays well with

- **[cross-exam](../cross-exam/)**: for weighing one outside opinion you already have, instead of generating several

---

<sub><a href="../../README.md#skill-index">← All skills</a> · <a href="SKILL.md">Read the SKILL.md</a></sub>
