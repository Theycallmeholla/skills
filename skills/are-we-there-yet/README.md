# Are We There Yet

<p align="center">
  <img src="../../docs/media/are-we-there-yet/front.svg" alt="Are We There Yet card front: Are we still headed the right way, and what's left?" width="48%">
  <img src="../../docs/media/are-we-there-yet/back.svg" alt="Are We There Yet card back: pins the original ask, sorts verified from reported progress, names drift, loops and your decisions, and lists what must be true before stopping" width="48%">
</p>

> **TL;DR:** In the middle of a long session, ask "are we there yet?" Claude stops and gives you an honest read: is the work still serving what you first asked for, what's actually proven done versus only said to be done, what's drifting or going in circles, what only you can decide, and what has to be true before you stop. It reports and changes nothing.

## Say this

`/are-we-there-yet` · `are we there yet` · `are we on track` · `where are we at` · `checkpoint` · `are we going in circles` · `what's left` · `are we drifting` · `is this scope creep` · `can we wrap this up`

## How it runs

```mermaid
flowchart LR
    O["Pin the objective<br/><i>+ every change since</i>"] --> S["Sort the work<br/>verified · reported · partial"]
    S --> P["Check for off-track patterns<br/><i>evidence only</i>"]
    P --> C["Challenge<br/>you and the agent"]
    C --> D["Decisions<br/>only you can make"]
    D --> N["Next action<br/>+ closeout checklist"]

    classDef gate fill:#1D2433,stroke:#1D1A16,color:#F6F1E7
    classDef step fill:#E3E7EE,stroke:#1D1A16,color:#1D1A16
    classDef out fill:#F6F1E7,stroke:#1D1A16,color:#1D1A16,stroke-width:3px
    class O gate
    class S,P,C,D step
    class N out
```

Changes to the goal are sorted by who made them: **authorized** (you said go), **user-floated** (you mentioned it, never said go), or **agent-introduced** (the agent added it on its own, which counts as drift unless the goal needs it).

## The five statuses

| Status | Means |
|---|---|
| **On track** | The work serves the objective and has moved since the last check |
| **Drifting** | Real effort is going to work nobody authorized |
| **Looping** | The same thing is being tried again with no new information |
| **Blocked** | Progress needs a decision, access, or someone outside the session |
| **Ready to close** | Every closeout criterion is met *and* verified |

## What you get

The report follows the template in the SKILL.md. Example for a fictional session adding CSV export to an invoicing app:

```markdown
**Bottom line:** Drifting. Export works, but the last hour went into a settings redesign nobody asked for.

**1. Objective**
Add a "Download CSV" button to the invoices page.
Authorized changes: include the tax column (you, turn 6)

**2. Status: Drifting**
Turns 14–22 rebuilt the settings page layout; it isn't part of the export.
Pushback: the agent called export "done" at turn 12, but no download was tested.

**3. Completed**
- Export endpoint: Verified (test output, turn 11)
- Download button: Reported, not verified

**4. Remaining**
1. Download a real CSV and open it: the only proof the button works

**5. Stop / defer**
- Stop: settings redesign: out of scope, never authorized

**6. Decisions needed**
None

**7. Next action**
Download one CSV from the invoices page and check the columns. Who: agent

**8. Closeout criteria**
- [ ] Button downloads a CSV with the tax column: Unverified (nobody has downloaded one yet)
```

<sub>Fictional session. The real template also covers the full Decisions block (question, why it's your call, options, recommendation, what's blocked).</sub>

## Ground rules

| Rule | Why |
|---|---|
| **Report only** | It never edits, fixes, or starts the next step. You decide what happens next |
| **Cheap** | Works from the conversation, with at most 3 quick read-only checks |
| **Evidence, not vibes** | Every drift or loop claim points at specific turns |
| **Reported is not verified** | "It's done" stays reported until there's proof in the session |
| **No new objectives** | No "while we're at it" ideas; only risks to the goal you stated |
| **Long ≠ looping, complex ≠ overengineered** | Hard problems take long sessions |

## Stat sheet

| | |
|---|---|
| **Input** | The conversation so far |
| **Output** | An eight-section report with one primary status |
| **Off-track patterns** | 7: scope creep, looping, circular reasoning, reopened decision, overengineering, repetitive investigation, false finish |
| **Repeat runs** | Opens with what changed since the last checkpoint; flags anything stuck across two |
| **Ships with** | `SKILL.md` only |

## Plays well with

- **[prove-it](../prove-it/)**: when the checkpoint says "reported, not verified", this proves it
- **[handoff](../handoff/)**: when the answer is "not there yet, and we're out of time"

---

<sub><a href="../../README.md#skill-index">← All skills</a> · <a href="SKILL.md">Read the SKILL.md</a></sub>
