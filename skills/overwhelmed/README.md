# Overwhelmed

<p align="center">
  <img src="../../docs/media/overwhelmed/front.svg" alt="Overwhelmed card front: Slows down, shrinks the world, one step at a time." width="48%">
  <img src="../../docs/media/overwhelmed/back.svg" alt="Overwhelmed card back: stops adding information, says where things stand and what to ignore, explains the one stuck idea from zero, then goes one step per turn" width="48%">
</p>

> **TL;DR:** When you're lost, foggy, or the last answer was just too much, say "I'm overwhelmed". Claude stops adding information. It says where things stand in one line, tells you what you can ignore, explains the one idea you're stuck on from zero, then walks you through one step at a time and waits for "done" before the next. It does every step it can do itself.

## Say this

`/overwhelmed` · `I'm overwhelmed` · `brain fog` · `I'm lost` · `I don't understand` · `I don't get it` · `hold my hand` · `walk me through it` · `slow down` · `I can't follow` · `huh?`

Point it at the stuck part: `/overwhelmed the DNS part`.

## Not the same as "make it shorter"

| You need | Use | What changes |
|---|---|---|
| Less text | [elihadhd](../elihadhd/) | The length and the shape of the answer |
| Less *load* | **overwhelmed** | The pace: one step per turn, almost no questions, Claude carries the plan |

"I don't understand" always means "your last message didn't land." It is never a request for more detail.

## How it runs

```mermaid
flowchart LR
    S["Stop<br/><i>no new info</i>"] --> R["Reset<br/>where we are · what to ignore · next"]
    R --> E["Explain the one stuck idea<br/>from zero"]
    E --> O["One step<br/>Step 2 of 4"]
    O --> W{"done or huh?"}
    W -->|done| O
    W -->|huh| G["Go smaller<br/>split it or do it for you"]
    G --> O

    classDef gate fill:#1D2433,stroke:#1D1A16,color:#F6F1E7
    classDef step fill:#E3E7EE,stroke:#1D1A16,color:#1D1A16
    class S gate
    class R,E,O,W,G step
```

## What you get

The first reply follows the reset shape in the SKILL.md. Example for a fictional website-email setup:

```markdown
Okay, slowing down.

**Where we are:** getting your website's emails to stop landing in spam.
**You can ignore:** the DMARC report stuff and the three record types. I'm keeping track of them.
**Next:** Nothing for you. I'm checking your current settings.

**In plain words:** your domain needs a note in its settings that says "these companies
are allowed to send email for me." Right now that note is missing one company.
```

Then one step per turn: exactly where to go, what to click, and what you'll see when it worked, ending with "Say **done**, or **huh** if it isn't working."

<sub>Fictional example.</sub>

## Ground rules

| Rule | What it looks like |
|---|---|
| **Questions cost energy** | Zero by default. If one can't be avoided: one yes/no per turn, with the recommended answer ready |
| **Take work off their plate** | If Claude's tools can do a step, Claude does it. Your steps are only sign-ins, approvals, physical actions or your own choices |
| **Never the same words twice** | On "huh": split the step, try another comparison, or do it for you |
| **Hold the thread** | "Where were we?" or "pause" gets a three-line note: where we are, what's done, the next step |
| **No talking down** | No "just", "simply", "obviously", or "as I mentioned" |

## Stat sheet

| | |
|---|---|
| **Input** | "I'm lost" or "I don't understand", optionally with the stuck part |
| **Output** | A short reset, then one step per turn until the task is done |
| **Per turn** | About 80 words |
| **Ends** | When the task is done or you say "I'm good", with one line on what's now true, any parked items, and whether the chat is safe to close |
| **Checking rules** | Unchanged: "done" still means verified |
| **Ships with** | `SKILL.md` only |

## Plays well with

- **[elihadhd](../elihadhd/)**: the everyday short-answer mode; this one is for when short isn't enough

---

<sub><a href="../../README.md#skill-index">← All skills</a> · <a href="SKILL.md">Read the SKILL.md</a></sub>
