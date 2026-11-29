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
| `/team-of-rivals doctor` | | Shows who's installed and logged in |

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
**Scoreboard:** Expert A = codex, B = claude, C = agy (after reveal). C held up, B folded in round 2.
```

<sub>Fictional run.</sub>

## Stat sheet

| | |
|---|---|
| **Rivals** | `claude`, `codex`, `agy` by default; `opencode` on request. The same CLI twice with different models is fine |
| **Rounds** | 1 (blind only), 2 (default, adds cross-exam) or 3 (adds rebuttal) |
| **Time** | About 2–4 minutes per round; 4 rivals, 2 rounds took about 7.5 minutes in testing |
| **Needs** | The CLIs installed and logged in on a Mac, Python 3.9+, git for build mode |
| **Privacy** | Each rival sends the task to its own vendor, so the task file carries no secrets, keys or client data |
| **Build mode** | Never merges or deletes on its own: it gives you the merge command and asks before cleanup |
| **Ships with** | `SKILL.md`, `scripts/rivals.py` (standard-library Python) |

## Plays well with

- **[cross-exam](../cross-exam/)**: for weighing one outside opinion you already have, instead of generating several

---

<sub><a href="../../README.md#skill-index">← All skills</a> · <a href="SKILL.md">Read the SKILL.md</a></sub>
